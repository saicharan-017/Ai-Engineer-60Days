"""Server-side grading and teacher-style error analysis."""
from __future__ import annotations

import re
from typing import Any


def _normalize(text: Any) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip().lower())


def extract_answer(answer: Any) -> Any:
    if isinstance(answer, dict):
        if "index" in answer:
            return answer["index"]
        if "text" in answer:
            return answer["text"]
        if "order" in answer:
            return answer["order"]
        if "code" in answer:
            return answer["code"]
        if "value" in answer:
            return answer["value"]
    return answer


def grade_answer(kind: str, options: list, answer_data: dict, submitted: Any) -> bool:
    submitted = extract_answer(submitted)
    answer_data = answer_data or {}
    if kind in {"mcq", "true_false", "predict_output", "find_error", "fill_blank"}:
        correct = answer_data.get("index")
        if correct is None:
            correct = answer_data.get("value")
        try:
            if int(submitted) == int(correct):
                return True
        except (TypeError, ValueError):
            pass
        if isinstance(submitted, str) and options:
            try:
                return int(submitted) == int(correct)
            except ValueError:
                idx = next((i for i, o in enumerate(options) if _normalize(o) == _normalize(submitted)), None)
                return idx is not None and idx == int(correct)
        return False
    if kind in {"short_answer", "explain", "scenario"}:
        text = _normalize(submitted)
        if not text:
            return False
        accepted = [_normalize(a) for a in answer_data.get("accept", [])]
        if any(text == a for a in accepted):
            return True
        keywords = [_normalize(k) for k in answer_data.get("keywords", [])]
        if keywords and all(k in text for k in keywords):
            return True
        # Tolerate short typos / inflection only for very short answers.
        if accepted and len(text) <= 40:
            return any(text in a or a in text for a in accepted)
        return False
    if kind == "order":
        expected = answer_data.get("order", [])
        try:
            return [int(x) for x in submitted] == [int(x) for x in expected]
        except (TypeError, ValueError):
            return False
    if kind == "code":
        code = str(submitted or "")
        normalized_code = _normalize(code)
        must = answer_data.get("contains", [])
        forbidden = answer_data.get("not_contains", [])
        if any(_normalize(item) not in normalized_code for item in must):
            return False
        if any(_normalize(item) in normalized_code for item in forbidden):
            return False
        return bool(code.strip())
    return False


def public_question(q) -> dict:
    """Serialize a lesson or assessment question without leaking answers."""
    return {
        "id": q.id,
        "kind": q.kind,
        "prompt": q.prompt,
        "options": q.options or [],
        "concept": q.concept,
        "skill": q.skill,
        "difficulty": q.difficulty,
        "anchor_order": getattr(q, "anchor_order", 0),
        "points": getattr(q, "points", 1),
    }


def reveal_question(q) -> dict:
    data = public_question(q)
    answer = q.answer or {}
    data.update(
        {
            "explanation": q.explanation,
            "misconception": q.misconception,
            "correct_index": answer.get("index"),
            "accepted_answer": answer.get("accept") or answer.get("text"),
            "correct_order": answer.get("order"),
            "sample_solution": answer.get("sample") if isinstance(answer, dict) else None,
        }
    )
    return data


def _error_line_number(stderr: str) -> int | None:
    matches = re.findall(r'line (\d+)', stderr)
    if matches:
        try:
            return int(matches[-1])
        except ValueError:
            return None
    return None


def _code_line(code: str, line_number: int | None) -> str | None:
    if not line_number or line_number < 1:
        return None
    lines = code.splitlines()
    if line_number <= len(lines):
        return lines[line_number - 1].strip()
    return None


GENERIC_EXAMPLES = {
    "NameError": 'name = "Ada"\nprint(name)',
    "TypeError": 'age = int("21")\nprint(age + 1)',
    "ValueError": 'number = int("42")\nprint(number)',
    "IndexError": 'items = [10, 20, 30]\nprint(items[0])',
    "KeyError": 'student = {"name": "Ada"}\nprint(student.get("age", "not provided"))',
    "AttributeError": 'name = "Ada"\nprint(name.upper())',
    "IndentationError": 'for i in range(3):\n    print(i)',
    "SyntaxError": 'for i in range(3):\n    print(i)',
    "ZeroDivisionError": 'total = 10\ncount = 2\nprint(total / count)',
    "RecursionError": 'def countdown(n):\n    if n == 0:\n        return\n    countdown(n - 1)\n\ncountdown(3)',
    "ModuleNotFoundError": 'import math\nprint(math.sqrt(16))',
    "Timeout": 'for i in range(3):\n    print(i)',
    "LogicalError": 'scores = [70, 85, 90]\naverage = sum(scores) / len(scores)\nprint(average)',
}


def analyze_error(code: str, stderr: str, stdout: str = "", logical_detail: str | None = None) -> dict:
    """Turn raw execution output into a structured, teacher-style explanation."""
    stderr = stderr or ""
    category = "Unknown"
    for name in [
        "IndentationError",
        "SyntaxError",
        "NameError",
        "TypeError",
        "ValueError",
        "IndexError",
        "KeyError",
        "AttributeError",
        "ZeroDivisionError",
        "RecursionError",
        "ModuleNotFoundError",
        "Timeout",
    ]:
        if name in stderr:
            category = name
            break
    if logical_detail:
        category = "LogicalError"

    line_number = _error_line_number(stderr)
    line_text = _code_line(code, line_number)
    message = ""
    error_match = re.search(r"(?:[A-Za-z]+Error|Exception): (.+)", stderr)
    if error_match:
        message = error_match.group(1).strip()

    name_match = re.search(r"name '([^']+)' is not defined", stderr)
    key_match = re.search(r"KeyError: ['\"]?([^'\"]+)['\"]?", stderr)
    attr_match = re.search(r"'([^']+)' object has no attribute '([^']+)'", stderr)
    int_match = re.search(r"invalid literal for int\(\) with base 10: '([^']*)'", stderr)
    index_match = re.search(r"list index out of range", stderr)

    base = {
        "category": category,
        "line": line_number,
        "line_text": line_text,
        "raw_message": message or stderr.strip().splitlines()[-1] if stderr.strip() else "",
        "hint": "",
        "what_happened": "",
        "why": "",
        "how_to_fix": "",
        "prevention": "",
        "corrected_example": GENERIC_EXAMPLES.get(category, ""),
        "logical_detail": logical_detail,
    }

    if category == "NameError":
        var = name_match.group(1) if name_match else "that name"
        base.update(
            what_happened=f"Python reached `{line_text or var}` and could not find any variable called `{var}`.",
            why=(
                f"Python evaluates names from top to bottom. `{var}` was either never assigned, assigned later, "
                "or spelled differently (Python is case-sensitive). A missing pair of quotes around text also causes this."
            ),
            hint=f"Look for the first place `{var}` should be created. Was that line executed before this one?",
            how_to_fix=f"Assign `{var}` before using it, or correct the spelling/case. If it is meant to be text, wrap it in quotes.",
            prevention="Trace your variables in order. After writing a variable name, mentally ask: 'what value does this name hold right now?'",
        )
    elif category == "TypeError":
        base.update(
            what_happened=f"An operation received a value of the wrong type. Python reported: {message or 'a type mismatch'}.",
            why=(
                "Values such as `\"5\"` (text) and `5` (number) look similar but behave differently. "
                "Mixing them in arithmetic, calling a non-function, or passing the wrong number of arguments triggers this."
            ),
            hint="Print the value and its type on the line above the failure: `print(value, type(value))`.",
            how_to_fix="Convert explicitly (`int(...)`, `float(...)`, `str(...)`) or pass the type the operation expects.",
            prevention="Treat types as part of the value. When data comes from input() or JSON, it is often a string — convert before maths.",
        )
    elif category == "ValueError":
        literal = int_match.group(1) if int_match else ""
        base.update(
            what_happened=f"Python found the right kind of value but an unusable one. {('It could not convert `' + literal + '` to an integer.') if literal else message}",
            why="A conversion or unpacking operation received content it cannot interpret, such as `int('hello')` or unpacking the wrong number of values.",
            hint="Check the exact content being converted — empty strings, decimal points and letters all break `int()`.",
            how_to_fix="Validate input before converting. For decimals use `float()`; strip whitespace; handle empty input.",
            prevention="Never assume user input is numeric. Guard conversions with a check or try/except.",
        )
    elif category == "IndexError":
        base.update(
            what_happened=f"Code asked for a position that does not exist in the sequence. {'The list index is outside its valid range.' if index_match else message}",
            why="Python lists are zero-indexed. A list of length 3 has valid indexes 0, 1 and 2. Index 3 is out of range. Empty lists have no index 0.",
            hint="Print `len(sequence)` and the index you are using. Compare them before accessing.",
            how_to_fix="Use `if index < len(items)` or loop directly over the list. Remember the last valid index is `len(items) - 1`.",
            prevention="Prefer `for item in items` over manual indexing. When indexing, assert the boundary first.",
        )
    elif category == "KeyError":
        key = key_match.group(1) if key_match else "the key"
        base.update(
            what_happened=f"The dictionary does not contain the key `{key}`.",
            why="Dictionaries only return values for keys that exist. A typo, different casing, or reading before writing all cause this.",
            hint=f"Print `dictionary.keys()` and compare them with `{key}`.",
            how_to_fix=f"Use `dictionary.get('{key}')` for a safe lookup, check `if key in dictionary`, or insert the key first.",
            prevention="Use `.get()` when a key is optional. Keep key names in constants when they are reused.",
        )
    elif category == "AttributeError":
        obj = attr_match.group(1) if attr_match else "that object"
        attr = attr_match.group(2) if attr_match else "that attribute"
        base.update(
            what_happened=f"A `{obj}` value was asked for `.{attr}`, which it does not have.",
            why="Methods belong to specific types. Lists use `.append()`, strings use `.lower()`, and dictionaries use `.get()`. Calling the wrong one, or calling on `None`, fails.",
            hint="Print `type(value)` to confirm what you are actually holding, and check for a function that returned `None`.",
            how_to_fix="Use a method that exists on that type, or convert to the correct type first.",
            prevention="Keep a small mental map of core methods: list → append/pop, str → split/strip/lower, dict → get/keys/items.",
        )
    elif category == "IndentationError":
        base.update(
            what_happened=f"Python relies on indentation to understand code blocks, and the spacing here is inconsistent. {message}",
            why="Lines inside an `if`, `for`, `while`, `def` or `class` must be indented consistently (normally 4 spaces). Mixing tabs and spaces also triggers this.",
            hint="Look at the line before the reported line: does it end with a colon and expect an indented block?",
            how_to_fix="Indent the body exactly one level deeper, and align sibling statements with each other.",
            prevention="Configure your editor to insert 4 spaces for Tab and keep blocks visually aligned.",
        )
    elif category == "SyntaxError":
        base.update(
            what_happened=f"Python could not parse the code. {message or 'The grammar is incomplete or invalid.'}",
            why="A missing colon, unbalanced bracket or quote, misspelled keyword, or an assignment inside a condition prevents the file from being parsed at all.",
            hint="Check the reported line and the line immediately before it for an unclosed bracket, quote, or missing `:`.",
            how_to_fix="Balance every `()`, `[]`, `{}` and quote; add `:` after `if`, `for`, `while`, `def` and `class`; use `==` for comparison.",
            prevention="Write small pieces and run often — syntax errors are cheapest when caught immediately.",
        )
    elif category == "ZeroDivisionError":
        base.update(
            what_happened="A division used zero as the denominator.",
            why="Division by zero is undefined in mathematics, so Python raises an error rather than inventing a value.",
            hint="Check the denominator just before dividing. Could it be zero for empty input?",
            how_to_fix="Guard with `if denominator != 0:` or return a sensible default for the empty case.",
            prevention="Treat every `len(...)` denominator as potentially zero and handle the empty collection explicitly.",
        )
    elif category == "RecursionError":
        base.update(
            what_happened="A recursive function kept calling itself without reaching a stopping condition.",
            why="Every recursive function needs a base case that returns without another call, and the input must move toward that base case.",
            hint="Find the base case. Then confirm each recursive call uses a smaller or simpler input.",
            how_to_fix="Add or fix the base case and make sure the recursive argument changes (for example `n - 1`).",
            prevention="Write the base case first, then the recursive step, and test with the smallest inputs.",
        )
    elif category == "ModuleNotFoundError":
        base.update(
            what_happened=f"A module could not be imported. {message}",
            why="The package may not be installed, or the name is misspelled. Some environments install for a different Python interpreter.",
            hint="Check the exact import name and whether that package is in the current environment.",
            how_to_fix="Install it with `pip install <package>` or use the standard-library alternative.",
            prevention="Keep a requirements file and verify imports in a clean environment before deploying.",
        )
    elif category == "Timeout":
        base.update(
            what_happened="The program did not finish within the time limit, so execution was stopped.",
            why="An infinite loop, a missing loop update, or an algorithm that is too slow for large inputs can exceed the limit.",
            hint="Does every `while` loop change a value that eventually makes its condition False?",
            how_to_fix="Ensure loop variables change, add a clear termination condition, and reduce repeated work.",
            prevention="Test with the smallest input first, then estimate how work grows as input grows.",
        )
    elif category == "LogicalError":
        base.update(
            what_happened="The code ran without crashing, but at least one test produced the wrong answer.",
            why=logical_detail or "The program's reasoning does not match the required rule. Python did what you wrote, not what you intended.",
            hint="Compare the smallest failing case step by step. Write the expected intermediate values on paper.",
            how_to_fix="Trace the values through the failing input, identify the first step where the value becomes wrong, then change that rule.",
            prevention="Use one tiny example you can compute by hand before running the full tests.",
            corrected_example=GENERIC_EXAMPLES["LogicalError"],
        )
    else:
        base.update(
            what_happened="The program stopped with an error we could not classify automatically.",
            why=message or "Read the last line of the traceback to see the error type, then look at the reported line.",
            hint="Start from the last line of the error and walk upward through the traceback.",
            how_to_fix="Reproduce the failure with the smallest possible input, then inspect the values on the failing line.",
            prevention="Run small pieces often and print intermediate values while debugging.",
        )

    if line_number:
        base["what_happened"] += f" Reported on line {line_number}."
    return base


def answer_preview(answer: Any) -> str:
    if isinstance(answer, (dict, list)):
        return str(answer)[:300]
    return str(answer)[:300]
