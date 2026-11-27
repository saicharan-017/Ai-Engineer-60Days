"""Secure Python execution through Judge0 (or an explicit local dev sandbox).

Student code is never executed in the API process. The default provider is a
remote Judge0 instance. The local runner exists only for development, is
disabled by default, and refuses to start in production.
"""
from __future__ import annotations

import asyncio
import json
import re
import secrets
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx

from ..config import settings
from .grading import analyze_error

RESULT_PREFIX = "__AE60_RESULT_"


@dataclass
class ExecutionResult:
    stdout: str = ""
    stderr: str = ""
    compile_output: str = ""
    status: str = "error"
    description: str = ""
    time_seconds: float = 0.0
    memory_kb: int | None = None
    provider: str = "judge0"
    exit_code: int | None = None
    error_type: str | None = None
    debug: dict[str, Any] | None = None
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def succeeded(self) -> bool:
        return self.status == "accepted"


STATUS_MAP = {
    1: ("queued", "In Queue"),
    2: ("running", "Processing"),
    3: ("accepted", "Accepted"),
    4: ("wrong_answer", "Wrong Answer"),
    5: ("time_limit", "Time Limit Exceeded"),
    6: ("compile_error", "Compilation Error"),
    7: ("runtime_error", "Runtime Error (SIGSEGV)"),
    8: ("runtime_error", "Runtime Error (SIGXFSZ)"),
    9: ("runtime_error", "Runtime Error (SIGFPE)"),
    10: ("runtime_error", "Runtime Error (SIGABRT)"),
    11: ("runtime_error", "Runtime Error (NZEC)"),
    12: ("runtime_error", "Runtime Error (Other)"),
    13: ("internal_error", "Internal Error"),
    14: ("exec_format_error", "Exec Format Error"),
}


async def _judge0_request(source: str, stdin: str, *, wall_limit: int | None = None) -> ExecutionResult:
    if not settings.judge0_url:
        return ExecutionResult(
            status="service_unavailable",
            description="Execution service is not configured",
            stderr="Code execution is unavailable right now. Ask your administrator to configure JUDGE0_URL.",
        )
    url = settings.judge0_url.rstrip("/") + "/submissions?base64_encoded=false&wait=true"
    headers = {"Content-Type": "application/json"}
    if settings.judge0_api_key:
        headers["X-Auth-Token"] = settings.judge0_api_key
        headers["X-RapidAPI-Key"] = settings.judge0_api_key
    payload = {
        "source_code": source,
        "language_id": settings.judge0_python_id,
        "stdin": stdin,
        "cpu_time_limit": min(settings.execution_timeout_seconds, wall_limit or settings.execution_timeout_seconds),
        "wall_time_limit": (wall_limit or settings.execution_timeout_seconds) + 4,
        "memory_limit": 128000,
        "enable_network": False,
        "redirect_stderr_to_stdout": False,
    }
    try:
        async with httpx.AsyncClient(timeout=settings.execution_timeout_seconds + 20) as client:
            response = await client.post(url, json=payload, headers=headers)
        if response.status_code == 429:
            return ExecutionResult(
                status="service_busy",
                description="Execution service rate limit reached",
                stderr="The secure execution service is receiving too many requests. Wait a few seconds and try again.",
            )
        if response.status_code == 401:
            return ExecutionResult(
                status="service_unavailable",
                description="Judge0 authentication failed",
                stderr="The execution service rejected its credentials. Check JUDGE0_API_KEY.",
            )
        if response.status_code >= 400:
            return ExecutionResult(
                status="service_unavailable",
                description=f"Execution service error ({response.status_code})",
                stderr="The execution service returned an unexpected error. Your code was not judged.",
            )
        data = response.json()
    except (httpx.TimeoutException, httpx.HTTPError):
        return ExecutionResult(
            status="service_unavailable",
            description="Execution service unreachable",
            stderr="Could not reach the execution service. Your code was not run. Please try again.",
        )

    status_id = (data.get("status") or {}).get("id", 13)
    status, description = STATUS_MAP.get(status_id, ("error", (data.get("status") or {}).get("description", "Error")))
    stdout = (data.get("stdout") or "")[: settings.max_output_chars]
    stderr = (data.get("stderr") or "")[: settings.max_output_chars]
    compile_output = (data.get("compile_output") or "")[: settings.max_output_chars]
    try:
        time_seconds = float(data.get("time") or 0)
    except (TypeError, ValueError):
        time_seconds = 0.0
    result = ExecutionResult(
        stdout=stdout,
        stderr=stderr,
        compile_output=compile_output,
        status=status,
        description=description,
        time_seconds=time_seconds,
        memory_kb=data.get("memory"),
        provider="judge0",
        exit_code=data.get("exit_code"),
        raw={k: v for k, v in data.items() if k in {"status", "time", "memory", "exit_code"}},
    )
    if status in {"compile_error", "runtime_error", "time_limit"} or stderr:
        combined = compile_output or stderr
        result.error_type = None
        if "SyntaxError" in combined:
            result.error_type = "SyntaxError"
        elif "IndentationError" in combined:
            result.error_type = "IndentationError"
        elif combined:
            match = re.search(r"([A-Za-z]+Error|Exception)", combined)
            result.error_type = match.group(1) if match else "RuntimeError"
        result.debug = analyze_error(source, combined, stdout)
    return result


LOCAL_DENY = re.compile(
    r"\b(import\s+(os|sys|subprocess|socket|shutil|ctypes|pathlib|multiprocessing|threading|importlib|builtins)"
    r"|from\s+(os|sys|subprocess|socket|shutil|ctypes|pathlib|multiprocessing|threading)\s+import"
    r"|__import__|open\s*\(|exec\s*\(|eval\s*\(|compile\s*\(|globals\s*\(|locals\s*\(|getattr\s*\(|setattr\s*\()",
    re.IGNORECASE,
)


def _local_run(source: str, stdin: str, wall_limit: int) -> ExecutionResult:
    if settings.is_production or not settings.allow_local_execution:
        return ExecutionResult(
            status="service_unavailable",
            description="Local execution is disabled",
            stderr="Secure execution is not configured. Set EXECUTION_PROVIDER=judge0 with a Judge0 URL.",
        )
    if LOCAL_DENY.search(source):
        return ExecutionResult(
            status="rejected",
            description="Blocked by the local development sandbox",
            stderr="This code uses a module or builtin that the local dev sandbox blocks. Use the remote Judge0 runner for unrestricted practice.",
        )
    with tempfile.TemporaryDirectory(prefix="ae60_") as tmp:
        path = Path(tmp) / "main.py"
        path.write_text(source, encoding="utf-8")
        limits = None
        if sys.platform != "win32":
            import resource

            def limits():  # pragma: no cover - POSIX only
                resource.setrlimit(resource.RLIMIT_CPU, (wall_limit, wall_limit + 1))
                resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))
                resource.setrlimit(resource.RLIMIT_NPROC, (16, 16))
                resource.setrlimit(resource.RLIMIT_FSIZE, (5 * 1024 * 1024, 5 * 1024 * 1024))

        try:
            completed = subprocess.run(
                [sys.executable, "-I", "main.py"],
                input=stdin,
                text=True,
                capture_output=True,
                timeout=wall_limit,
                cwd=tmp,
                env={"PYTHONIOENCODING": "utf-8", "PATH": ""},
                preexec_fn=limits if sys.platform != "win32" else None,
            )
        except subprocess.TimeoutExpired:
            return ExecutionResult(
                status="time_limit",
                description="Time Limit Exceeded",
                stderr="Time Limit Exceeded",
                provider="local-dev",
                error_type="Timeout",
                debug=analyze_error(source, "Timeout"),
            )
    stderr = (completed.stderr or "")[: settings.max_output_chars]
    stdout = (completed.stdout or "")[: settings.max_output_chars]
    status = "accepted" if completed.returncode == 0 else "runtime_error"
    result = ExecutionResult(
        stdout=stdout,
        stderr=stderr,
        status=status,
        description="Accepted" if status == "accepted" else "Runtime Error",
        provider="local-dev",
        exit_code=completed.returncode,
    )
    if stderr:
        result.debug = analyze_error(source, stderr, stdout)
        result.error_type = result.debug.get("category")
    return result


async def execute_python(code: str, stdin: str = "", *, wall_limit: int | None = None) -> ExecutionResult:
    if not code.strip():
        return ExecutionResult(status="rejected", description="Empty program", stderr="Write some Python code first.")
    if len(code) > 20000:
        return ExecutionResult(status="rejected", description="Program too large", stderr="Keep submissions under 20,000 characters.")
    if settings.execution_provider == "local":
        return await asyncio.to_thread(_local_run, code, stdin, wall_limit or settings.execution_timeout_seconds)
    return await _judge0_request(code, stdin, wall_limit=wall_limit)


def make_harness(problem, token: str) -> str:
    """Build the server-side test harness for a function-style problem.

    Only inputs are embedded. Expected outputs stay on the server.
    """
    cases = [case.get("input", []) for case in (problem.test_cases or [])]
    marker = RESULT_PREFIX + token + "__"
    func = problem.function_name or "solve"
    return f"""

# ---- AI Engineer 60 hidden test harness ----
import json as __ae_json, io as __ae_io, contextlib as __ae_ctx
__ae_cases = {json.dumps(cases)}
__ae_results = []
for __ae_i, __ae_args in enumerate(__ae_cases):
    __ae_buf = __ae_io.StringIO()
    try:
        with __ae_ctx.redirect_stdout(__ae_buf):
            __ae_value = {func}(*__ae_args)
        __ae_results.append({{"i": __ae_i, "ok": True, "out": __ae_json.dumps(__ae_value, sort_keys=True, default=str), "stdout": __ae_buf.getvalue()[:1000]}})
    except Exception as __ae_error:
        __ae_results.append({{"i": __ae_i, "ok": False, "err": f"{{type(__ae_error).__name__}}: {{__ae_error}}", "stdout": __ae_buf.getvalue()[:1000]}})
print("")
print("{marker}" + __ae_json.dumps(__ae_results))
"""


def parse_harness_output(stdout: str, token: str) -> list[dict] | None:
    marker = RESULT_PREFIX + token + "__"
    if marker not in stdout:
        return None
    payload = stdout.rsplit(marker, 1)[1].strip().splitlines()[0]
    try:
        parsed = json.loads(payload)
        return parsed if isinstance(parsed, list) else None
    except (ValueError, IndexError):
        return None


def outputs_match(expected: Any, actual: Any) -> bool:
    if isinstance(expected, bool) or isinstance(actual, bool):
        return expected == actual
    if isinstance(expected, (int, float)) and isinstance(actual, (int, float)):
        return abs(float(expected) - float(actual)) < 1e-6
    if isinstance(expected, (list, tuple)) and isinstance(actual, (list, tuple)):
        if len(expected) != len(actual):
            return False
        return all(outputs_match(e, a) for e, a in zip(expected, actual))
    if isinstance(expected, dict) and isinstance(actual, dict):
        return expected.keys() == actual.keys() and all(outputs_match(expected[k], actual[k]) for k in expected)
    return expected == actual


def compare_text(expected: str, actual: str) -> bool:
    def clean(value: str) -> list[str]:
        return [line.rstrip() for line in (value or "").replace("\r\n", "\n").strip().split("\n")]

    return clean(expected) == clean(actual)


async def run_free_code(code: str, stdin: str = "") -> ExecutionResult:
    from .progress import log_activity  # local import to avoid a cycle

    return await execute_python(code, stdin)


async def judge_submission(problem, code: str) -> tuple[list[dict], ExecutionResult, str | None]:
    """Execute a submission against all test cases.

    Returns (test_results, execution, fatal_error). If fatal_error is set, no
    reliable per-test results exist (compile error, harness failure, etc.).
    """
    token = secrets.token_hex(8)
    if problem.mode == "function":
        harness = make_harness(problem, token)
        execution = await execute_python(code + harness, "", wall_limit=problem.time_limit_seconds)
        results = parse_harness_output(execution.stdout, token)
        fatal = None
        if results is None:
            if execution.status == "compile_error":
                fatal = "Your code has a syntax error, so no test cases ran."
            elif execution.status == "time_limit":
                fatal = "Your program exceeded the time limit before finishing the tests."
            elif execution.status == "service_unavailable":
                fatal = execution.stderr or "The execution service is unavailable."
            else:
                fatal = "The test harness could not collect results. Check that your function is named correctly and does not call sys.exit()."
            return [], execution, fatal
        test_results = []
        for case, result in zip(problem.test_cases or [], results):
            expected = case.get("expected")
            actual_raw = result.get("out") if result.get("ok") else None
            try:
                actual = json.loads(actual_raw) if actual_raw is not None else None
            except (TypeError, ValueError):
                actual = actual_raw
            passed = bool(result.get("ok")) and outputs_match(expected, actual)
            test_results.append(
                {
                    "index": result.get("i", len(test_results)),
                    "passed": passed,
                    "input": case.get("input"),
                    "expected": expected,
                    "actual": actual if result.get("ok") else (result.get("err") or ""),
                    "hidden": bool(case.get("hidden", True)),
                    "error": result.get("err"),
                    "runtime_ms": int(execution.time_seconds * 1000),
                    "memory_kb": execution.memory_kb,
                }
            )
        # If the harness ran but some cases errored, surface the first runtime error.
        first_error = next((r["error"] for r in test_results if r.get("error")), None)
        if first_error and execution.status == "accepted":
            execution.status = "runtime_error"
            execution.stderr = first_error
            execution.description = "Runtime Error"
            execution.debug = analyze_error(code, first_error)
        return test_results, execution, None

    # stdout mode: each test case is an independent run
    test_results = []
    execution = ExecutionResult(status="accepted", description="Accepted")
    for index, case in enumerate(problem.test_cases or []):
        stdin = str(case.get("input", ""))
        run = await execute_python(code, stdin, wall_limit=problem.time_limit_seconds)
        execution = run
        if run.status in {"service_unavailable", "service_busy"}:
            return [], run, run.stderr or "Execution service unavailable."
        actual = run.stdout
        passed = run.status == "accepted" and compare_text(str(case.get("expected", "")), actual)
        test_results.append(
            {
                "index": index,
                "passed": passed,
                "input": case.get("input"),
                "expected": case.get("expected"),
                "actual": actual or run.stderr,
                "hidden": bool(case.get("hidden", True)),
                "error": run.stderr or None,
                "runtime_ms": int(run.time_seconds * 1000),
                "memory_kb": run.memory_kb,
            }
        )
    if any(r.get("error") for r in test_results):
        first = next(r for r in test_results if r.get("error"))
        execution.status = "runtime_error"
        execution.debug = analyze_error(code, first["error"] or "", execution.stdout)
    return test_results, execution, None
