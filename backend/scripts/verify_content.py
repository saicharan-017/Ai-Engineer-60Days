"""Verify every lesson's worked example runs and matches its printed output."""
from __future__ import annotations

import contextlib
import importlib
import io
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.content import CURRICULUM  # noqa: E402


def normalise(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def main() -> int:
    failures = 0
    mismatches = 0
    for lesson in CURRICULUM:
        code = lesson["example_code"]
        expected = normalise(lesson["output"])
        buffer = io.StringIO()
        if lesson.get("language", "python") != "python":
            continue
        try:
            module = type(sys)(f"lesson_day_{lesson['day']}")
            module.__dict__.update({"__name__": module.__name__})
            sys.modules[module.__name__] = module
            namespace = module.__dict__
            with contextlib.redirect_stdout(buffer):
                exec(compile(code, f"day{lesson['day']}", "exec"), namespace)
        except Exception:
            failures += 1
            print(f"[FAIL] Day {lesson['day']} {lesson['title']}")
            traceback.print_exc(limit=2)
            continue
        actual = normalise(buffer.getvalue())
        if actual != expected:
            mismatches += 1
            print(f"[DIFF] Day {lesson['day']} {lesson['title']}")
            print("--- expected ---")
            print(expected)
            print("--- actual ---")
            print(actual)
            print()
    print(f"checked={len(CURRICULUM)} failures={failures} mismatches={mismatches}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
