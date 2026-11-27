from .schema import L, Q

PY = ["Python"]

DAYS = [
    L(
        day=13,
        week=3,
        title="Functions: packaging logic into reusable units",
        goal="Define functions with parameters and return values, and understand local scope.",
        objectives=["Define and call functions", "Pass arguments and return values", "Explain local vs global scope", "Refactor repeated code into a function"],
        concept=(
            "A **function** is a named block of code that performs one job. It can accept inputs (**parameters**) and produce an output with `return`. "
            "Calling the function runs its body and hands back the return value. Functions are the basic unit of reuse and testing."
        ),
        why=(
            "Duplicated code drifts out of sync. A function gives one place to fix a bug, one place to test, and a name that explains intent. "
            "Backend endpoints, data cleaning steps and retrieval components are all functions with clear inputs and outputs."
        ),
        real_world=(
            "A FastAPI route handler is a function. `chunk_text(document)` returns chunks. `embed(text)` returns a vector. "
            "`calculate_cost(tokens)` returns a price. Small functions compose into systems."
        ),
        analogy=(
            "A function is a vending machine. You insert inputs (coins and a selection), it performs a fixed process, and it returns an output (a snack). "
            "You do not need to know its internal wiring to use it — only what goes in and what comes out."
        ),
        mechanics=[
            "`def` creates the function and binds it to a name; the body does not run yet.",
            "Parameters are local names filled by the arguments at call time.",
            "Python executes the body from top to bottom.",
            "`return` sends a value back and exits the function immediately.",
            "Without `return`, the function returns None.",
        ],
        syntax='''def average(numbers):
    if not numbers:
        return 0
    return sum(numbers) / len(numbers)

score = average([70, 80, 90])
print(score)''',
        syntax_note=(
            "Parameters live inside the function; arguments are the actual values supplied by the caller. "
            "A function can return any object, including a tuple or dictionary. Keep each function focused on one job."
        ),
        example_title="a reusable XP calculator",
        example_code='''def lesson_xp(base=20, passed=True):
    """Return XP for a lesson, with a bonus for passing."""
    if not passed:
        return 0
    return base + 5

def progress_percent(completed, total):
    if total <= 0:
        return 0.0
    return completed / total * 100

print(lesson_xp())
print(lesson_xp(passed=False))
print(f"Progress: {progress_percent(12, 45):.1f}%")''',
        line_by_line=[
            "`def lesson_xp(...)` defines a function with one required input and one optional input.",
            "The docstring documents the contract for humans and tools.",
            "An early return handles the failure case before the main calculation.",
            "The second function guards against a zero total, avoiding division by zero.",
            "Calling `lesson_xp()` uses the default base and passed values.",
            "The formatted progress call returns a float, then displays one decimal place.",
        ],
        output="""25
0
Progress: 26.7%""",
        mistakes=[
            ("def greet():\nprint(\"Hi\")", "The function body is not indented.", "Indent the body four spaces."),
            ("def add(a, b):\n    a + b", "The expression is computed but not returned, so the caller receives None.", "Use `return a + b`."),
            ("result = add(2)\nprint(result)", "The function requires two arguments; one is missing -> TypeError.", "Pass both arguments or give the second a default."),
            ("def f():\n    x = 1\nprint(x)", "x is local to the function and does not exist outside it.", "Return x, or define x in the outer scope deliberately."),
        ],
        debug=(
            'def total(prices):\n    result = 0\n    for price in prices:\n        result += price\n\nprint(total([10, 20]))',
            "None",
            "The function calculates the total but never returns it. The print receives the default return value, None. There is no error, which makes this a logical bug.",
            "Add `return result` at the end of the function, aligned with the loop. Then the caller receives 30. Whenever a function result is None unexpectedly, check every path for a return.",
        ),
        practice=(
            "Write `study_report(minutes_list)` that returns a dictionary with total minutes, average minutes, and days studied. "
            "Return zeros for an empty list. Print the report for a list of seven values.",
            "def study_report(minutes_list):\n    # compute and return a dict\n    ...\n\nprint(study_report([60, 0, 90, 30]))\n",
            ["Guard the empty list before dividing.", "Count days with minutes > 0.", "Return one dictionary with three keys."],
            "A dict with total 180, average 45.0 and days_studied 3 for the example.",
        ),
        summary=[
            "Functions name reusable behaviour.",
            "Parameters are inputs; return values are outputs.",
            "No return means None.",
            "Local variables disappear when the function ends.",
        ],
        assignment=(
            "Refactor yesterday's word-frequency code into three functions: `clean_text`, `count_words`, `top_words`. "
            "Each should have one job, type hints and a short docstring. Print the top three results from a sample paragraph."
        ),
        questions=[
            Q("mcq", "What does a function return if it has no return statement?", options=["0", "An empty string", "None", "An error"], correct=2, explanation="Python functions implicitly return None when no return executes.", concept="return values", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\ndef double(x):\n    return x * 2\n\nprint(double(5) + 1)\n```", options=["10", "11", "12", "None"], correct=1, explanation="double(5) returns 10, then 1 is added, giving 11.", concept="return values", anchor=2),
            Q("find_error", "Why does `print(total([10, 20]))` print None?\n\n```python\ndef total(items):\n    result = sum(items)\n```", options=["sum is invalid", "the function never returns result", "items must be a tuple", "print returns None"], correct=1, explanation="The function computes result but does not return it, so the call evaluates to None.", concept="return statements", anchor=4),
            Q("short_answer", "What is the difference between a parameter and an argument?", accept=["a parameter is the name in the definition", "an argument is the actual value passed", "parameters are placeholders, arguments are real values"], keywords=["definition", "value"], explanation="Parameters are names in the function definition; arguments are the concrete values supplied when calling it.", concept="functions", anchor=5),
            Q("true_false", "A variable created inside a function is available outside it.", options=["True", "False"], correct=1, explanation="It is local to the function's scope. Return it if the caller needs it.", concept="scope", anchor=8),
        ],
        skills=PY,
    ),
    L(
        day=14,
        week=3,
        title="Arguments, defaults and clean function design",
        goal="Design functions with clear contracts using defaults, keyword arguments and type hints.",
        objectives=["Use default and keyword arguments", "Understand *args and **kwargs", "Add type hints and docstrings", "Recognise side effects"],
        concept=(
            "Python offers flexible ways to pass arguments: positional, keyword, default, variable positional (`*args`) and variable keyword (`**kwargs`). "
            "A **contract** is the promise a function makes: what it expects, what it returns, and what side effects it has. "
            "Type hints and docstrings document that contract without changing runtime behaviour."
        ),
        why=(
            "Clear contracts make code predictable and testable. Defaults reduce repetition, keyword arguments make calls readable, and type hints "
            "help editors catch mistakes before runtime. Good function design keeps AI pipelines composable and debuggable."
        ),
        real_world=(
            "SDK functions use keyword arguments for configuration (`model=...`, `temperature=...`). `**kwargs` forwards options through wrappers. "
            "FastAPI uses dependency functions with well-defined inputs and outputs."
        ),
        analogy=(
            "A coffee order form has required fields (size), optional fields (milk, sugar), and a special notes box for anything extra. "
            "Defaults keep the form short; keywords let you fill only what matters; **kwargs is the notes box."
        ),
        mechanics=[
            "Positional arguments are matched by order.",
            "Keyword arguments are matched by name and can appear after positionals.",
            "Default values are evaluated once when the function is defined — never use a mutable default like `[]`.",
            "`*args` collects extra positional arguments into a tuple.",
            "`**kwargs` collects extra keyword arguments into a dictionary.",
        ],
        syntax='''def make_study_plan(days, *, minutes=120, skills=None):
    skills = skills or []
    return {"days": days, "minutes": minutes, "skills": skills}

plan = make_study_plan(45, minutes=90, skills=["Python", "RAG"])
print(plan)''',
        syntax_note=(
            "The `*` after `days` makes the remaining parameters keyword-only, preventing accidental positional mistakes. "
            "Type hints such as `minutes: int` are documentation checked by tools like mypy; they do not enforce types at runtime."
        ),
        example_title="a safe function with a mutable default avoided",
        example_code='''from typing import Optional

def add_skill(skill: str, skills: Optional[list[str]] = None) -> list[str]:
    """Return a new skill list with skill appended."""
    if skills is None:
        skills = []
    return skills + [skill]

first = add_skill("Python")
second = add_skill("SQL", first)
print(first)
print(second)
print(add_skill("RAG", []))''',
        line_by_line=[
            "The annotation says skill must be text and the second argument may be a list or None.",
            "The docstring states the contract: a new list is returned.",
            "Inside, None is replaced with a fresh list, so calls never share state.",
            "`skills + [skill]` creates a new list rather than mutating the caller's list.",
            "The first call uses the default and returns a one-item list.",
            "The second call passes the first list and returns a new, independent list with two items.",
        ],
        output="""['Python']
['Python', 'SQL']
['RAG']""",
        mistakes=[
            ("def add(item, items=[]):\n    items.append(item)\n    return items", "The default list is created once and shared across calls.", "Use `items=None` and create a new list inside."),
            ("make_plan(minutes=90, 45)", "A positional argument cannot follow a keyword argument.", "Use `make_plan(45, minutes=90)`."),
            ("def f(*args, **kwargs):\n    print(args, kwargs)", "This is valid, but assuming args is a list is wrong — it is a tuple.", "Treat args as an iterable and kwargs as a dict."),
            ("def f(x: int) -> int:\n    return str(x)", "The annotation is not enforced, so an incorrect return value can drift silently.", "Use a type checker and keep annotations accurate."),
        ],
        debug=(
            'def log_session(topic, minutes=0, tags=[]):\n    tags.append(topic)\n    return tags\n\nprint(log_session("Python"))\nprint(log_session("SQL"))',
            "['Python']\n['Python', 'SQL']",
            "No error is raised, but the second call unexpectedly contains Python. The default list was created once and reused, so both calls mutate the same object.",
            "Use an immutable default: `tags=None`, then `tags = [] if tags is None else tags.copy()`. This is one of Python's most important beginner traps.",
        ),
        practice=(
            "Write `build_prompt(question, *, context=None, style='concise', max_words=120)`. It returns an f-string containing the question and either "
            "the context or a note that no context was supplied. Test it with positional and keyword calls.",
            "def build_prompt(question, *, context=None, style=\"concise\", max_words=120):\n    # return a formatted prompt string\n    ...\n",
            ["Use keyword-only parameters after *.", "Guard context with `if context`.", "Include style and max_words in the returned text."],
            "A prompt string that includes the question and a clear 'no context' note when context is omitted.",
        ),
        summary=[
            "Keyword arguments make calls self-documenting.",
            "Never use mutable defaults.",
            "`*args` is a tuple; `**kwargs` is a dictionary.",
            "Type hints document intent; tests verify behaviour.",
        ],
        assignment=(
            "Refactor three of your earlier scripts into functions with keyword-only configuration, type hints and docstrings. "
            "Write one test call for the normal case and one for each failure case, including an empty list."
        ),
        questions=[
            Q("mcq", "Why is `def f(items=[])` dangerous?", options=["Lists cannot be defaults", "The same list is shared across calls", "It raises SyntaxError", "It makes the parameter required"], correct=1, explanation="Default values are evaluated once at definition time, so every call that uses the default shares the same list.", concept="mutable defaults", anchor=1, difficulty="medium"),
            Q("predict_output", "What is printed?\n\n```python\ndef greet(name, greeting=\"Hi\"):\n    return f\"{greeting}, {name}\"\n\nprint(greet(\"Ada\", greeting=\"Hello\"))\n```", options=["Hi, Ada", "Hello, Ada", "Hello Ada", "Error"], correct=1, explanation="The keyword argument overrides the default greeting.", concept="keyword arguments", anchor=2),
            Q("find_error", "What is wrong with `call(1, x=2, 3)`?", options=["too many arguments", "positional argument after keyword", "x must be a string", "nothing"], correct=1, explanation="Once a keyword argument appears, later arguments must also be keywords.", concept="argument order", anchor=4),
            Q("short_answer", "What is a side effect in a function?", accept=["when a function changes state outside itself", "modifying a global or input", "printing or writing to a file", "a change beyond the return value"], keywords=["outside", "change"], explanation="A side effect is an observable change beyond returning a value, such as mutating an argument, writing a file or printing.", concept="side effects", anchor=5, difficulty="medium"),
            Q("true_false", "Type hints enforce types at runtime.", options=["True", "False"], correct=1, explanation="Python does not enforce annotations at runtime; tools and tests validate them.", concept="type hints", anchor=8),
        ],
        skills=PY,
    ),
    L(
        day=15,
        week=3,
        title="Comprehensions: expressing transformations clearly",
        goal="Build list, set and dictionary comprehensions and know when not to use one.",
        objectives=["Write list comprehensions with conditions", "Build dict and set comprehensions", "Transform and filter data", "Prefer readability over cleverness"],
        concept=(
            "A **comprehension** builds a new collection from an iterable in one expression. "
            "`[expr for item in iterable if condition]` combines a loop, a transformation and an optional filter. "
            "Dict and set comprehensions use the same idea with different brackets."
        ),
        why=(
            "Comprehensions reduce boilerplate and make data transformations read like a description: 'clean each tag, keep non-empty ones'. "
            "They are heavily used in data preparation and API serialization. But nesting them deeply hurts readability, so judgment matters."
        ),
        real_world=(
            "Cleaning a list of documents, extracting ids from API responses, building a mapping from question ids to answers, "
            "and filtering retrieved chunks by score are all natural comprehension jobs."
        ),
        analogy=(
            "A comprehension is an assembly line with an optional quality gate. Every item is transformed by the same station, "
            "and a filter can discard items before they reach the output bin."
        ),
        mechanics=[
            "Start with the output expression you want for one item.",
            "Add `for item in iterable` to walk the source.",
            "Add `if condition` to keep only matching items.",
            "Use square brackets for a list, braces for a set, and `key: value` braces for a dict.",
            "The result is a brand-new collection; the source is unchanged.",
        ],
        syntax='''words = ["  RAG ", "python", "", "AGENT"]
clean = [word.strip().lower() for word in words if word.strip()]
lengths = {word: len(word) for word in clean}
print(clean)
print(lengths)''',
        syntax_note=(
            "The condition goes after the `for`, not before it. For an if/else transformation, the syntax becomes "
            "`[a if cond else b for item in items]` — this is an expression, not a filter."
        ),
        example_title="filtering retrieved chunks by score",
        example_code='''chunks = [
    {"text": "RAG grounds answers", "score": 0.91},
    {"text": "Old notes", "score": 0.22},
    {"text": "Vector search", "score": 0.78},
]
strong = [chunk["text"] for chunk in chunks if chunk["score"] >= 0.5]
score_map = {chunk["text"]: chunk["score"] for chunk in chunks}
vocabulary = {word.lower() for text in strong for word in text.split()}

print(strong)
print(score_map["Vector search"])
print(sorted(vocabulary))''',
        line_by_line=[
            "The input is a list of dictionaries, one per retrieved chunk.",
            "The comprehension extracts the text only when the score meets the threshold.",
            "The dict comprehension maps each text to its score.",
            "The set comprehension uses two `for` clauses: one per text, then one per word.",
            "Lowercasing normalises words; the set removes duplicates.",
            "Sorting gives a deterministic display for the unordered set.",
        ],
        output="""['RAG grounds answers', 'Vector search']
0.78
['answers', 'grounds', 'rag', 'search', 'vector']""",
        mistakes=[
            ("[x for x in items if x > 0 if x < 10]", "Multiple ifs are valid but can become hard to read.", "Combine with `and` for clarity: `if 0 < x < 10`."),
            ("[word.strip() for word in words if word]", "This is fine, but the strip result is not used in the filter, so whitespace-only items still pass.", "Use a variable or filter on `word.strip()`."),
            ("{item: item for item in items}.append(...)", "Comprehensions create a collection; they are not for side effects.", "Use a normal loop when you need to log, write or mutate."),
            ("Deeply nested triple comprehensions", "Correct but unreadable and hard to debug.", "Split into named steps or use a function."),
        ],
        debug=(
            'numbers = [1, 2, 3, 4]\nsquares = [number ** 2 for number in numbers if number % 2 == 0]\nprint(squares)',
            "[4, 16]",
            "This is not an error: it is the expected result. The filter keeps even numbers before squaring, so 1 and 3 are excluded. "
            "Many learners expect all squares and are surprised by the filter order.",
            "Read the comprehension left to right: expression, loop, condition. Remove the `if` if all values should be transformed. "
            "When debugging, rewrite it as a loop and print each intermediate item.",
        ),
        practice=(
            "Given a list of expense dictionaries with `amount` and `category`, build: a list of amounts above 100, a dict of totals per category, "
            "and a set of categories. Print all three.",
            "expenses = [\n    {\"amount\": 250, \"category\": \"study\"},\n    {\"amount\": 80, \"category\": \"food\"},\n    {\"amount\": 400, \"category\": \"study\"},\n]\n# three comprehensions\n",
            ["Filter with amount > 100.", "For totals, use sum inside a dict comprehension over unique categories.", "A set comprehension collects categories."],
            "Amounts [250, 400]; totals {'study': 650, 'food': 80}; categories {'study', 'food'}.",
        ),
        summary=[
            "Comprehensions combine transformation and filtering.",
            "Square brackets make lists; braces make sets or dicts.",
            "The filter belongs after the for clause.",
            "Use a normal loop when you need side effects or readability suffers.",
        ],
        assignment=(
            "Write a data-cleaning script: given a list of messy skill strings, produce a clean sorted list, a dict of skill lengths, "
            "and a set of initial letters. Use comprehensions and explain each in one comment."
        ),
        questions=[
            Q("mcq", "What does `[x * 2 for x in range(4)]` produce?", options=["[0, 2, 4, 6]", "[2, 4, 6, 8]", "[0, 1, 2, 3]", "[1, 2, 3, 4]"], correct=0, explanation="range(4) yields 0,1,2,3; each is doubled to 0,2,4,6.", concept="list comprehensions", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nwords = [\"a\", \"bb\", \"ccc\"]\nprint([len(w) for w in words if len(w) > 1])\n```", options=["[1, 2, 3]", "[2, 3]", "['bb', 'ccc']", "[3]"], correct=1, explanation="Only words longer than one character remain, then their lengths are collected: 2 and 3.", concept="comprehension filters", anchor=2),
            Q("find_error", "What is wrong with `{word: len(word) for word in words}`?", options=["Dict comprehensions cannot use len", "nothing is wrong", "it needs a condition", "braces create a set"], correct=1, explanation="This is valid dict comprehension syntax, producing word → length pairs.", concept="dict comprehensions", anchor=4),
            Q("short_answer", "When should you avoid a comprehension?", accept=["when it becomes hard to read", "when you need side effects", "when the logic is complex", "when it is deeply nested"], keywords=["read", "side effect"], explanation="Avoid comprehensions when they become hard to read, need side effects, or require deeply nested logic.", concept="readability", anchor=5, difficulty="medium"),
            Q("true_false", "A list comprehension modifies the source list in place.", options=["True", "False"], correct=1, explanation="It creates a new list; the source remains unchanged unless you reassign it.", concept="comprehensions", anchor=8),
        ],
        skills=PY,
    ),
    L(
        day=16,
        week=3,
        title="Modules, packages and the standard library",
        goal="Organise code across files and use Python's standard library confidently.",
        objectives=["Import modules in different forms", "Use math, statistics and datetime", "Create your own module", "Manage packages with pip and venv"],
        concept=(
            "A **module** is a Python file whose functions and values can be imported by another file. A **package** is a folder of modules. "
            "The standard library ships with Python and includes tools for maths, dates, JSON, files, HTTP and testing. "
            "Virtual environments isolate project dependencies."
        ),
        why=(
            "Real projects span many files. Imports let you reuse code without copying it, and the standard library saves you from reinventing "
            "common utilities. Virtual environments prevent one project's package versions from breaking another."
        ),
        real_world=(
            "A backend imports `fastapi`, `sqlalchemy` and internal modules such as `services.ai`. An AI pipeline imports `json`, `pathlib`, "
            "`datetime` and vector-database clients. Dependency isolation is standard deployment practice."
        ),
        analogy=(
            "A module is a toolbox. You can take the whole box (`import math`) and use `math.sqrt`, or take one tool (`from math import sqrt`). "
            "A package is a shelving unit of toolboxes. A virtual environment is a separate workshop per project, so tools do not get mixed up."
        ),
        mechanics=[
            "`import module` loads the module and binds its name.",
            "`from module import name` binds one name directly.",
            "`import module as alias` avoids long or conflicting names.",
            "Python searches the current directory, installed packages and the standard library.",
            "`if __name__ == \"__main__\":` runs code only when the file is executed directly, not when imported.",
        ],
        syntax='''import math
from statistics import mean
from datetime import date, timedelta

print(math.sqrt(81))
print(mean([70, 80, 90]))
print(date(2026, 12, 10) + timedelta(days=1))''',
        syntax_note=(
            "Prefer explicit imports at the top of the file. Avoid `from module import *` because it hides where names came from. "
            "Standard-library modules need no installation; third-party packages do."
        ),
        example_title="a study-date planner using the standard library",
        example_code='''from datetime import date, timedelta
from statistics import mean

start = date(2026, 12, 10)
study_dates = []
cursor = start

while len(study_dates) < 5:
    if cursor.weekday() != 6:          # 6 = Sunday
        study_dates.append(cursor)
    cursor += timedelta(days=1)

print([d.isoformat() for d in study_dates])
print("Average day number:", mean([1, 2, 3, 4, 5]))''',
        line_by_line=[
            "Two standard-library modules are imported; no installation is required.",
            "`date(2026, 12, 10)` creates the course start date.",
            "The while loop continues until five study days are collected.",
            "`weekday()` returns 6 for Sunday, so Sundays are skipped.",
            "`timedelta(days=1)` adds exactly one calendar day.",
            "The list comprehension converts each date to an ISO string for printing.",
            "`mean` from statistics computes the arithmetic average.",
        ],
        output="""['2026-12-10', '2026-12-11', '2026-12-12', '2026-12-14', '2026-12-15']
Average day number: 3""",
        mistakes=[
            ("import math\nsqrt(16)", "The module is imported but the function is not bound directly.", "Use `math.sqrt(16)` or `from math import sqrt`."),
            ("from math import *", "Wildcard imports obscure names and can overwrite your own.", "Import only the names you need, or alias the module."),
            ("Naming a file json.py", "It shadows the standard-library json module and breaks imports.", "Choose project-specific names such as `json_utils.py`."),
            ("pip install into the global interpreter", "Dependencies collide between projects.", "Create and activate a virtual environment first."),
        ],
        debug=(
            'from datetime import datetime\n\nstart = datetime(2026, 12, 10)\nprint(start + 1)',
            'Traceback (most recent call last):\n  File "main.py", line 4, in <module>\n    print(start + 1)\nTypeError: unsupported operand type(s) for +: \'datetime.datetime\' and \'int\'',
            "A datetime is not a number. Adding 1 does not mean 'one day'; Python needs an explicit duration object.",
            "Import timedelta and add `timedelta(days=1)`. Explicit time arithmetic avoids ambiguity around days, months and time zones.",
        ),
        practice=(
            "Create a module `study_utils.py` with `study_dates(start, count)` that returns the next count non-Sunday dates. "
            "Import it from `main.py`, print five dates and the weekday name of the first date.",
            "# study_utils.py\ndef study_dates(start, count):\n    ...\n\n# main.py\n# import and call\n",
            ["Use timedelta and weekday().", "The returned item should be a date object.", "Use strftime('%A') for the weekday name."],
            "Five ISO dates skipping Sunday, plus the first weekday name.",
        ),
        summary=[
            "Modules make code reusable across files.",
            "The standard library covers dates, maths, files, JSON and more.",
            "Use explicit imports and `__main__` guards.",
            "Virtual environments isolate dependencies per project.",
        ],
        assignment=(
            "Split the expense tracker into `expenses.py` (logic), `storage.py` (JSON persistence) and `main.py` (CLI). "
            "Use imports and a `__main__` guard. Document how to run it in a fresh virtual environment."
        ),
        questions=[
            Q("mcq", "Which import binds only `sqrt`?", options=["import math", "from math import sqrt", "import math.sqrt", "from math import *"], correct=1, explanation="`from math import sqrt` imports the function name directly into the current namespace.", concept="imports", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nimport math\nprint(math.floor(3.9))\n```", options=["3", "4", "3.9", "Error"], correct=0, explanation="`floor` rounds down to the nearest integer, producing 3.", concept="standard library", anchor=2),
            Q("find_error", "Why might `import json` fail after you create `json.py` in your project?", options=["json is not installed", "your file shadows the standard module", "json requires an API key", "you need __init__.py"], correct=1, explanation="The local file takes precedence on the import path and shadows the standard-library json module.", concept="module resolution", anchor=4, difficulty="medium"),
            Q("short_answer", "What problem does a virtual environment solve?", accept=["isolates dependencies per project", "separates package versions", "prevents package conflicts", "keeps project libraries separate"], keywords=["depend", "isolat"], explanation="A virtual environment gives each project its own package set, avoiding version conflicts with other projects.", concept="environments", anchor=5),
            Q("true_false", "Code guarded by `if __name__ == \"__main__\":` runs when the file is imported.", options=["True", "False"], correct=1, explanation="It runs only when executed directly, not when imported as a module.", concept="main guard", anchor=8),
        ],
        skills=PY,
    ),
    L(
        day=17,
        week=3,
        title="Files and JSON: making data survive",
        goal="Read and write text and JSON safely, and persist real application data.",
        objectives=["Open files with with", "Read, write and append text", "Serialize and parse JSON", "Handle missing files and bad data"],
        concept=(
            "Files store data outside the program's memory. `with open(path, mode, encoding=...)` opens a file and guarantees it is closed. "
            "**JSON** is a text format for structured data that maps directly to Python dictionaries and lists. It is the common language "
            "between a frontend, a backend and an LLM API."
        ),
        why=(
            "Without persistence, every restart loses progress. Files are the simplest durable store and the basis of configuration, logs, "
            "CSV imports and JSON APIs. Reading untrusted files safely is also a security concern."
        ),
        real_world=(
            "An expense tracker saves to `expenses.json`. RAG ingests PDFs and stores extracted text. Services load configuration from `.env` "
            "or JSON. Every LLM API sends and receives JSON."
        ),
        analogy=(
            "A program's memory is a whiteboard: fast, but wiped when the room is cleaned. A file is a filing cabinet: slower, but still there tomorrow. "
            "JSON is a standard filing format so any tool can open the drawer."
        ),
        mechanics=[
            "Choose a path and mode: `r` read, `w` overwrite, `a` append.",
            "Always specify `encoding=\"utf-8\"` for text.",
            "Use `with` so the file closes even if an error occurs.",
            "`json.dump(obj, file)` writes an object; `json.load(file)` reads one.",
            "Handle FileNotFoundError and JSONDecodeError explicitly.",
        ],
        syntax='''import json
from pathlib import Path

path = Path("expenses.json")
data = [{"title": "Course", "amount": 499}]

with path.open("w", encoding="utf-8") as handle:
    json.dump(data, handle, indent=2)

with path.open(encoding="utf-8") as handle:
    loaded = json.load(handle)

print(loaded[0]["amount"])''',
        syntax_note=(
            "`json.dumps` returns a string; `json.dump` writes to a file. `json.loads` parses a string; `json.load` reads a file. "
            "Mode `w` truncates the file immediately — use `a` for appended logs and a temporary file plus replace for critical rewrites."
        ),
        example_title="a safe JSON save/load round trip",
        example_code='''import json
from pathlib import Path

path = Path("study_log.json")
entry = {"day": 17, "minutes": 118, "skills": ["files", "json"]}

with path.open("w", encoding="utf-8") as file:
    json.dump(entry, file, indent=2)

with path.open(encoding="utf-8") as file:
    restored = json.load(file)

print(restored)
print(type(restored["skills"]), restored["skills"][0])
print(path.exists(), path.stat().st_size > 0)''',
        line_by_line=[
            "`json` and `pathlib` come from the standard library.",
            "The entry is a normal Python dictionary containing a nested list.",
            "`Path.open` creates the file with UTF-8 encoding.",
            "`json.dump` serializes the dictionary into JSON text inside the file.",
            "The file is reopened in read mode using `with`.",
            "`json.load` parses the JSON back into Python objects.",
            "The restored object has the same shape; the list is a Python list again.",
        ],
        output="""{'day': 17, 'minutes': 118, 'skills': ['files', 'json']}
<class 'list'> files
True True""",
        example_note="The file is created in the current working directory. In production, use a configured data directory rather than `.`.",
        mistakes=[
            ("file = open(\"data.json\")\ndata = json.load(file)", "The file is never explicitly closed and errors are unhandled.", "Use a `with` block and catch FileNotFoundError."),
            ("json.load(\"{...}\")", "`load` expects a file object; a string needs `loads`.", "Use `json.loads(text)` for strings."),
            ('open("data.json", "w")  # no encoding', "Platform default encodings differ and can corrupt non-ASCII text.", 'Pass `encoding="utf-8"` explicitly.'),
            ("json.dump(data, file) then reading before closing", "Buffered content may not be flushed until the file closes.", "Write inside `with` and read after the block."),
        ],
        debug=(
            'import json\n\nwith open("missing.json") as file:\n    data = json.load(file)',
            'Traceback (most recent call last):\n  File "main.py", line 3, in <module>\n    with open("missing.json") as file:\nFileNotFoundError: [Errno 2] No such file or directory: \'missing.json\'',
            "The program assumes a file exists because it expects one from a previous step. A fresh environment has no such file, so opening fails.",
            "Handle absence explicitly: initialise `data = []` when the file does not exist, or create it first. For malformed content, catch `json.JSONDecodeError` separately so users get a precise message.",
        ),
        practice=(
            "Build a JSON-backed study log: load a list (or start empty), append today's entry, save it, then print the total minutes across all entries. "
            "Use UTF-8 and indent=2. Run it twice and verify the log grows.",
            "from pathlib import Path\nimport json\n\npath = Path(\"study_log.json\")\n# load or initialise, append, save, summarise\n",
            ["Catch FileNotFoundError when loading.", "Use a list for multiple entries.", "Sum entry['minutes'] across the list."],
            "A valid JSON file with two entries after two runs and a correct total.",
        ),
        summary=[
            "Use `with open(..., encoding='utf-8')` for text files.",
            "JSON maps to dicts and lists, the backbone of APIs.",
            "`dump`/`load` work with files; `dumps`/`loads` work with strings.",
            "Handle missing files and malformed JSON explicitly.",
        ],
        assignment=(
            "Extend the study log into a small reports tool: load entries, compute total and average minutes, find the best day, "
            "and write a `report.json` containing the summary. Handle a missing or corrupt log without crashing."
        ),
        questions=[
            Q("mcq", "Which function reads JSON from a file object?", options=["json.loads", "json.load", "json.dump", "json.parse"], correct=1, explanation="`json.load(file)` reads and parses JSON from a file. `loads` parses a string.", concept="json", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nimport json\ntext = '{\"a\": 1, \"b\": [2, 3]}'\ndata = json.loads(text)\nprint(data[\"b\"][1])\n```", options=["1", "2", "3", "[2, 3]"], correct=2, explanation="The JSON array becomes a Python list; index 1 is the second value, 3.", concept="json parsing", anchor=2),
            Q("find_error", "Why can opening a file in `w` mode be dangerous when saving critical data?", options=["it is slower", "it truncates the file before writing", "it requires JSON", "it prevents reading"], correct=1, explanation="Write mode empties the file immediately. If the program fails mid-write, previous data is lost. Use a temp file and atomic replace.", concept="file modes", anchor=4, difficulty="medium"),
            Q("short_answer", "Why should you pass `encoding=\"utf-8\"` when opening a text file?", accept=["to handle non-ascii text consistently", "so unicode characters are read correctly", "encodings differ across platforms", "to avoid decode errors"], keywords=["encoding", "utf-8"], explanation="Explicit UTF-8 ensures text with non-ASCII characters is read and written consistently across platforms.", concept="encodings", anchor=5),
            Q("true_false", "`json.dumps` writes directly to a file.", options=["True", "False"], correct=1, explanation="`dumps` returns a string; `dump` writes to a file object.", concept="json", anchor=8),
        ],
        skills=PY,
    ),
    L(
        day=18,
        week=3,
        title="Exceptions and the Expense Tracker project",
        goal="Handle failures gracefully and build a persistent expense tracker end to end.",
        objectives=["Catch specific exceptions", "Use try/except/else/finally", "Raise custom exceptions", "Persist expenses as JSON"],
        concept=(
            "An **exception** is Python's way of reporting that an operation could not complete. Unhandled, it stops the program. "
            "A `try/except` block lets you recover, translate the failure into a useful message, or clean up. `else` runs when no exception "
            "occurred; `finally` always runs."
        ),
        why=(
            "Real systems fail: networks time out, users type letters into number fields, files are corrupt. Resilient software distinguishes "
            "expected failures (invalid input) from unexpected bugs (a typo in code) and handles each appropriately."
        ),
        real_world=(
            "An API returns 400 for invalid input, 401 for auth failure and 500 for unexpected errors. A RAG pipeline retries a rate-limited "
            "embedding call but refuses to silently continue with missing data. Cleanup blocks close files and database sessions."
        ),
        analogy=(
            "An exception is a fire alarm. Ignoring it does not remove the fire. A good response has a specific plan for each alarm type, "
            "a safe shutdown (`finally`), and a clear message to the people affected — without pretending everything is fine."
        ),
        mechanics=[
            "Put only the risky statements inside `try`.",
            "Catch the most specific exception that you can handle.",
            "Use `else` for code that should run only on success.",
            "Use `finally` for cleanup that must always run.",
            "Raise a custom exception when a business rule is violated.",
        ],
        syntax='''def parse_amount(text):
    try:
        amount = float(text)
    except ValueError as error:
        raise ValueError("Amount must be a number") from error
    if amount <= 0:
        raise ValueError("Amount must be positive")
    return amount

print(parse_amount("19.99"))''',
        syntax_note=(
            "Never use a bare `except:` — it also catches KeyboardInterrupt and hides programming errors. `except Exception` is a broad fallback "
            "for boundaries such as an API handler, where you log the error and return a safe response."
        ),
        example_title="a validated expense with cleanup",
        example_code='''import json

def add_expense(expenses, title, raw_amount):
    if not title.strip():
        raise ValueError("Title is required")
    try:
        amount = float(raw_amount)
    except (TypeError, ValueError):
        raise ValueError("Amount must be a number")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")

    expense = {"title": title.strip(), "amount": round(amount, 2)}
    expenses.append(expense)
    return expense

expenses = []
for title, amount in [("Course", "499"), ("Book", "abc"), ("Lunch", "12.5")]:
    try:
        added = add_expense(expenses, title, amount)
    except ValueError as error:
        print(f"Skipped {title}: {error}")
    else:
        print(f"Added {added['title']}: {added['amount']}")

print("Saved:", json.dumps(expenses))''',
        line_by_line=[
            "The function validates before mutating, so bad input never creates a half-record.",
            "`float(raw_amount)` is the only risky conversion and sits inside try.",
            "A specific ValueError is re-raised with a user-friendly message.",
            "The business rule rejects zero and negative amounts.",
            "The caller loops over sample records, handling each failure independently.",
            "`else` runs only when the function returns successfully.",
            "The final output is valid JSON, ready to persist.",
        ],
        output="""Added Course: 499.0
Skipped Book: Amount must be a number
Added Lunch: 12.5
Saved: [{"title": "Course", "amount": 499.0}, {"title": "Lunch", "amount": 12.5}]""",
        mistakes=[
            ("try:\n    ...\nexcept:\n    pass", "A bare except hides every error, so bugs silently corrupt data.", "Catch specific exceptions and log or re-raise unexpected ones."),
            ("try:\n    data = load()\n    result = process(data)\nexcept ValueError:\n    ...", "Too much code inside try makes it unclear what failed.", "Keep the try block as small as possible."),
            ("raise Exception(\"bad\")", "Too generic to handle precisely.", "Define `class InvalidExpense(ValueError)` and raise it."),
            ("except ValueError:\n    return None", "Returning None pushes the failure downstream where it may crash later.", "Return a clear result or raise an error the caller must handle."),
        ],
        debug=(
            'def load(path):\n    with open(path) as file:\n        return json.load(file)\n\ndata = load("expenses.json")',
            'Traceback (most recent call last):\n  File "main.py", line 5, in <module>\n    data = load("expenses.json")\nFileNotFoundError: [Errno 2] No such file or directory',
            "The first run has no file yet, so raising FileNotFoundError is expected. Treating first-run absence as a crash makes the app unusable.",
            "Handle the expected case in the loader: return `[]` when the file is missing. Catch `JSONDecodeError` separately and back up or repair corrupt data. Do not swallow both errors with one broad except.",
        ),
        practice=(
            "Build the Expense Tracker core: a list of expenses loaded from JSON, functions `add_expense`, `total_by_category`, and `save`, "
            "plus validation that rejects empty titles and non-positive amounts. Print a summary after adding three valid and two invalid expenses.",
            "import json\nfrom pathlib import Path\n\nDATA = Path(\"expenses.json\")\n\ndef load_expenses():\n    ...\n\ndef add_expense(expenses, title, amount, category):\n    ...\n",
            ["Validate before appending.", "Use try/except around float conversion.", "Save with indent=2 and UTF-8.", "Compute totals with a dict."],
            "A valid expenses.json with only valid records and a category summary.",
        ),
        summary=[
            "Catch specific exceptions you can actually handle.",
            "Keep try blocks small; use else and finally deliberately.",
            "Validate business rules and raise clear errors.",
            "Persist only fully validated records.",
        ],
        assignment=(
            "Complete Project 1: Python Expense Tracker. Features: add, list, filter by category, total, save/load JSON, and clear error messages. "
            "Then write a README with setup, usage and three sample runs. Commit it to GitHub with a .gitignore."
        ),
        questions=[
            Q("mcq", "Which block runs only when no exception occurs?", options=["try", "except", "else", "finally"], correct=2, explanation="The else block of a try statement runs only if the try completes without raising.", concept="exception flow", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\ntry:\n    value = int(\"abc\")\nexcept ValueError:\n    print(\"invalid\")\nfinally:\n    print(\"done\")\n```", options=["invalid", "done", "invalid then done", "No output"], correct=2, explanation="ValueError is caught and printed, then finally always runs and prints done.", concept="exception flow", anchor=2),
            Q("find_error", "Why is `except: pass` dangerous?", options=["it is a syntax error", "it hides unexpected bugs and failures", "it is slower", "it catches only ValueError"], correct=1, explanation="A bare except with pass silently ignores every error, including programming mistakes, making systems unreliable.", concept="exception handling", anchor=4),
            Q("short_answer", "Why validate an expense before appending it to the list?", accept=["to avoid saving invalid records", "so bad data does not corrupt state", "to keep data consistent"], keywords=["invalid", "valid"], explanation="Validation before mutation prevents partial or corrupt records and keeps the persisted data trustworthy.", concept="validation", anchor=5),
            Q("true_false", "`finally` runs even when an exception is raised.", options=["True", "False"], correct=0, explanation="finally is designed for cleanup and always runs, whether the try succeeded, failed, or returned.", concept="exception flow", anchor=8),
        ],
        skills=PY,
    ),
]
