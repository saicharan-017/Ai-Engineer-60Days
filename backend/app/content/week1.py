from .schema import L, Q

PY = ["Python"]

DAYS = [
    L(
        day=1,
        week=1,
        title="Meet Python: your first working program",
        goal="Run Python, print your first output, and understand what each character of a program means.",
        objectives=[
            "Explain what a program is",
            "Run a Python file and the interactive shell",
            "Use print() with strings and numbers",
            "Recognise your first syntax error",
        ],
        concept=(
            "Python is a programming language: a precise way to give a computer instructions. "
            "A **program** is a saved list of those instructions. Python reads the file from top to bottom, "
            "one line at a time, and performs each instruction. The instruction you will use first is `print()`, "
            "which sends a value to the screen."
        ),
        why=(
            "Every AI application you will build later — an expense tracker, a FastAPI service, a RAG assistant — "
            "starts with the same idea: run instructions in order and inspect the result. Learning to run a tiny program "
            "removes the fear of the environment before any logic gets complicated."
        ),
        real_world=(
            "`print()` is how engineers inspect values while debugging. Production systems also write to logs, but the "
            "first diagnostic step in almost every Python bug is still printing a variable and looking at it."
        ),
        analogy=(
            "Think of a recipe. The file is the recipe card, Python is the cook, and each line is one instruction. "
            "The cook does not invent steps or skip ahead — they follow the card from top to bottom. "
            "`print()` is the moment the cook shows you the dish."
        ),
        mechanics=[
            "You write instructions in a `.py` file (or the interactive shell).",
            "The Python interpreter reads the file and checks the grammar (syntax).",
            "If the grammar is valid, it executes statements from top to bottom.",
            "`print(...)` evaluates the value inside the parentheses and displays it.",
            "Execution ends after the last line, or stops at the first unhandled error.",
        ],
        syntax='print("Hello, AI Engineer!")',
        syntax_note=(
            "`print` is a built-in function. Parentheses contain its arguments, and text values (strings) need quotes. "
            "Numbers do not: `print(60)` prints 60. You can print several values separated by commas: "
            '`print("Day", 1)` prints `Day 1`.'
        ),
        example_title="a two-line program with comments",
        example_code='''# This is a comment: Python ignores it.
print("Hello, AI Engineer!")
print("Today is study day 1.")''',
        line_by_line=[
            "`# This is a comment...` — a note for humans. Python skips everything after `#` on that line.",
            '`print("Hello, AI Engineer!")` — calls the function `print` with the string `Hello, AI Engineer!`.',
            "The string is written inside double quotes so Python knows it is text, not a variable name.",
            '`print("Today is study day 1.")` — a second independent instruction. It runs after the first.',
        ],
        output="""Hello, AI Engineer!
Today is study day 1.""",
        example_note="Notice there is no semicolon at the end. In Python, a new line ends a statement.",
        mistakes=[
            ("print(Hello)", "`Hello` is treated as a variable, but no variable with that name exists.", 'Use quotes: `print("Hello")`.'),
            ("Print(\"Hello\")", "Python is case-sensitive. `Print` is not `print`.", "Use lowercase `print`."),
            ('print("Hello)', "The opening quote is never closed, so the string never ends.", 'Close both quotes: `print("Hello")`.'),
            ('print(“Hello”)', "Smart/curly quotes from a document editor are not valid Python quotes.", 'Use straight quotes `"` or `\'`.'),
        ],
        debug=(
            'print("Hello, AI Engineer!)',
            'File "main.py", line 1\n    print("Hello, AI Engineer!)\n          ^\nSyntaxError: unterminated string literal (detected at line 1)',
            "Python found an opening double quote and then reached the end of the line without a closing quote. It cannot decide where the text ends.",
            'Add the missing closing quote: `print("Hello, AI Engineer!")`. Run again and check that the text appears once.',
        ),
        practice=(
            "Print three lines: your name, your target role, and one AI product you want to build. Use exactly one `print()` per line.",
            'print("Your name")\n# add two more print lines below\n',
            ["Each line starts with print and parentheses.", "Text goes inside quotes.", "Run the program and read the output before changing it."],
            "Three lines of text, each on its own line, with no error.",
        ),
        summary=[
            "A program is an ordered list of instructions.",
            "Python executes top to bottom and stops at an unhandled error.",
            "`print()` displays values; strings need quotes; Python is case-sensitive.",
            "A comment starts with `#` and is ignored by Python.",
        ],
        assignment=(
            "Create a file called `day01.py` that prints a three-line introduction. Then intentionally remove a closing quote, "
            "run it, read the error, and restore the quote. Write one sentence in your notes describing what the error meant."
        ),
        questions=[
            Q("mcq", "What does `print(\"AI\")` do?", options=["Stores the text AI in a variable", "Displays the text AI", "Deletes the text AI", "Asks the user for input"], correct=1, explanation="`print()` is a built-in function that displays its argument in the console.", misconception="`print` does not save anything; it only displays.", concept="print output", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nprint(\"AI\")\nprint(\"Engineer\")\n```", options=["AI Engineer", "AI\\nEngineer on two lines", "Nothing", "AIEngineer"], correct=1, explanation="Each `print()` adds a newline by default, so the two calls produce two separate lines.", misconception="Some learners expect print to join lines automatically; each call ends with a newline unless changed.", concept="print output", anchor=2),
            Q("find_error", "Which line contains an error?\n\n```python\nprint(\"Start\")\nPrint(\"Next\")\nprint(\"Done\")\n```", options=["Line 1", "Line 2", "Line 3", "No error"], correct=1, explanation="Python is case-sensitive. `Print` with a capital P is an undefined name, so line 2 raises `NameError`.", misconception="Capitalising a built-in does not make it work.", concept="Python syntax", anchor=4, difficulty="medium"),
            Q("short_answer", "Why does text need quotes in Python? Answer in one sentence.", accept=["because text must be a string", "quotes mark text as a string", "to tell python it is text not a variable", "it identifies a string", "so python knows it is text"], keywords=["string"], explanation="Quotes create a string literal. Without them, Python treats the characters as a name it should look up.", misconception="Quotes are not decoration; they change how Python interprets the characters.", concept="strings", anchor=5, difficulty="medium"),
            Q("true_false", "Python generally executes lines from top to bottom.", options=["True", "False"], correct=0, explanation="Python executes statements in order, which is why a variable must be assigned before it is used.", concept="execution order", anchor=8),
        ],
        skills=PY,
    ),
    L(
        day=2,
        week=1,
        title="Variables: naming and remembering values",
        goal="Store values in variables, reassign them safely, and follow Python naming rules.",
        objectives=["Create and reassign variables", "Apply valid naming rules", "Trace variable values over time", "Use f-strings to build readable output"],
        concept=(
            "A **variable** is a name that refers to a value stored in memory. You create it with an assignment: "
            "`name = \"Ada\"`. The left side is the name; the right side is evaluated first, then the name is bound to the result. "
            "Reading a variable later retrieves whatever value it currently points to."
        ),
        why=(
            "Programs need to remember data between steps: a user's score, an API key, the total of an expense list. "
            "Variables let you name data instead of repeating it, and a good name makes code readable without comments."
        ),
        real_world=(
            "A recommendation service stores `user_id`, `recent_items` and `similarity_score`. Later, a RAG pipeline stores "
            "`query_embedding` and `retrieved_chunks`. Clear variable names are how engineers keep complex flows understandable."
        ),
        analogy=(
            "A variable is a labelled box. The label is the name, the content is the value. `score = 10` puts 10 in the box named score. "
            "`score = 20` replaces the content. Reading `score` opens the box and looks inside — it does not remember the old 10."
        ),
        mechanics=[
            "Python evaluates the right-hand side of `=` first.",
            "It then binds the left-hand name to that resulting value.",
            "Reading the name later returns the current value.",
            "Reassignment replaces the binding; the old value is not automatically kept.",
            "Names must start with a letter or underscore and may contain letters, digits and underscores.",
        ],
        syntax='''student_name = "Ada"
study_days = 45
student_name = "Grace"   # rebinding
print(student_name)
print(f"{student_name} has {study_days} days to practise.")''',
        syntax_note=(
            "`=` means assignment, not mathematical equality. Comparison uses `==`. An f-string starts with `f` and puts "
            "expressions inside `{ }`, which is the cleanest way to combine text and values."
        ),
        example_title="tracking XP across a lesson",
        example_code='''xp = 0
xp = xp + 20
xp = xp + 10
name = "Ada"
print(f"{name} earned {xp} XP")
print("Type of xp:", type(xp))''',
        line_by_line=[
            "`xp = 0` creates the name `xp` and points it at 0.",
            "`xp = xp + 20` evaluates the right side using the old value (0 + 20), then rebinds `xp` to 20.",
            "`xp = xp + 10` repeats the process: 20 + 10 becomes 30.",
            '`name = "Ada"` binds a string to another name.',
            "The f-string inserts the current values of `name` and `xp` into the sentence.",
            "`type(xp)` reports the value's type, here `<class 'int'>`.",
        ],
        output="""Ada earned 30 XP
Type of xp: <class 'int'>""",
        mistakes=[
            ("2name = \"Ada\"", "Names cannot begin with a digit.", "Start with a letter or underscore: `student_2`."),
            ("user-name = \"Ada\"", "A hyphen is read as subtraction, not part of a name.", "Use snake_case: `user_name`."),
            ("score == 10", "`==` compares; it does not create a variable.", "Use a single `=` for assignment."),
            ("print(score)", "`score` was never assigned before this line (or is misspelled).", "Assign it first and check spelling/case."),
        ],
        debug=(
            'student_name = "Ada"\nprint(Student_name)',
            "Traceback (most recent call last):\n  File \"main.py\", line 2, in <module>\n    print(Student_name)\nNameError: name 'Student_name' is not defined",
            "The variable was created as `student_name` with a lowercase s. Python names are case-sensitive, so `Student_name` is a different, non-existent name.",
            "Match the case exactly: `print(student_name)`. A good editor highlights the mismatch before you even run.",
        ),
        practice=(
            "Create `name`, `target_role` and `weekly_hours`. Print one sentence using an f-string that includes all three values.",
            'name = "Your name"\ntarget_role = "AI Engineer"\nweekly_hours = 10\n# print one sentence below\n',
            ["An f-string starts with f before the quote.", "Put each variable inside curly braces.", "No need to convert numbers with str() inside an f-string."],
            "One readable sentence containing the name, role and hours.",
        ),
        summary=[
            "`=` binds a name to a value; `==` compares values.",
            "The right side is evaluated before assignment.",
            "Use snake_case and descriptive names.",
            "f-strings interpolate expressions directly into text.",
        ],
        assignment=(
            "Write a small XP ledger: start with 0 XP, add 20 for a lesson, add 10 for a check, subtract 5 for a skipped hint, "
            "then print a sentence with the final total. Predict the result on paper before running it."
        ),
        questions=[
            Q("mcq", "After this code, what is the value of `score`?\n\n```python\nscore = 10\nscore = score + 5\nscore = 2\n```", options=["10", "15", "2", "17"], correct=2, explanation="Assignment replaces the binding. The final statement rebinds `score` to 2.", misconception="Earlier values are not accumulated unless you explicitly use them on the right side.", concept="reassignment", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nname = \"Ada\"\nname = \"Grace\"\nprint(name)\n```", options=["Ada", "Grace", "Ada Grace", "NameError"], correct=1, explanation="The second assignment rebinds `name` to \"Grace\" before the print runs.", concept="reassignment", anchor=2),
            Q("find_error", "Which name is invalid in Python?", options=["user_name", "_total", "student2", "2student"], correct=3, explanation="A variable name cannot start with a digit, so `2student` is a syntax error.", misconception="Digits may appear inside a name, just not at the beginning.", concept="variable naming", anchor=4),
            Q("short_answer", "What is the difference between `=` and `==` in Python?", accept=["= assigns a value and == compares values", "equals assigns and double equals compares", "assignment versus comparison", "= is assignment, == is comparison"], keywords=["assign", "compar"], explanation="`=` binds a value to a name. `==` asks whether two values are equal and produces True or False.", misconception="Typing `==` when you meant to assign creates a comparison that does nothing on its own.", concept="assignment vs comparison", anchor=5, difficulty="medium"),
            Q("true_false", "A variable can be reassigned to a value of a different type.", options=["True", "False"], correct=0, explanation="Python is dynamically typed. `x = 1` can be followed by `x = \"one\"`; the name now refers to a string.", concept="dynamic typing", anchor=8),
        ],
        skills=PY,
    ),
    L(
        day=3,
        week=1,
        title="Data types and safe conversion",
        goal="Identify Python's core types and convert user input without crashing.",
        objectives=["Use int, float, str, bool and None", "Inspect values with type()", "Convert with int(), float() and str()", "Handle input() correctly"],
        concept=(
            "Every value has a **type** that determines what operations make sense. The core beginner types are "
            "`int` (whole numbers), `float` (decimals), `str` (text), `bool` (`True`/`False`) and `None` (absence of a value). "
            "`input()` always returns a **string**, even when the user types digits."
        ),
        why=(
            "Most beginner crashes come from mixing types: adding text to a number, calling a string method on an integer, "
            "or assuming input is numeric. Explicit conversion makes data flow predictable and is essential when handling JSON, "
            "forms and API requests later."
        ),
        real_world=(
            "An API receives JSON where a price may arrive as `\"19.99\"`. Before calculating a total you convert with `float()`. "
            "A database returns `None` for a missing field, and your code must handle it rather than doing arithmetic on nothing."
        ),
        analogy=(
            "Types are container shapes. You cannot pour a litre of water into a label — you need a bottle. "
            "`int()` reshapes compatible content into a number bottle, `str()` reshapes it into a text label. "
            "Some content simply does not fit, which is why `int(\"hello\")` fails."
        ),
        mechanics=[
            "Python infers a value's type from how it is written: `42` is int, `42.0` is float, quotes make a str.",
            "`type(value)` reports the exact type.",
            "`int()`, `float()` and `str()` create a new value of the requested type when conversion is valid.",
            "`input(\"prompt\")` displays a prompt, waits, and always returns a str.",
            "A failed conversion raises `ValueError` instead of silently guessing.",
        ],
        syntax='''age_text = input("Age: ")      # always str
age = int(age_text)            # convert
price = float("19.99")
label = str(42)
print(type(age), type(price), type(label))
print(age + 1)''',
        syntax_note=(
            "Conversion is explicit and checked. `bool(\"\")` is False and `bool(\"False\")` is True because any non-empty string is truthy — "
            "convert booleans from text carefully rather than relying on `bool()`."
        ),
        example_title="a tiny profile card",
        example_code='''name = "Ada"
age = 24
height_m = 1.68
is_learning = True
nickname = None

print(f"{name} is {age} years old and {height_m} m tall.")
print("Learning:", is_learning)
print("Nickname:", nickname)
print(type(age), type(height_m), type(is_learning))''',
        line_by_line=[
            '`name = "Ada"` stores a string.',
            "`age = 24` stores an int; no quotes means a number.",
            "`height_m = 1.68` stores a float.",
            "`is_learning = True` stores a bool; capitalisation matters.",
            "`nickname = None` stores the singleton None, representing 'no value yet'.",
            "The f-string formats all values; `None` prints as the word None.",
            "The final line confirms the three distinct types.",
        ],
        output="""Ada is 24 years old and 1.68 m tall.
Learning: True
Nickname: None
<class 'int'> <class 'float'> <class 'bool'>""",
        example_note="Quotes around 24 would make it text. `\"24\" + 1` raises a TypeError; `24 + 1` is 25.",
        mistakes=[
            ('age = input("Age: ")\nprint(age + 1)', "`input()` returns a string, so string + int is a TypeError.", 'Convert first: `age = int(input("Age: "))`.'),
            ('int("19.99")', "`int()` does not accept decimal text.", 'Use `float("19.99")` or convert after rounding deliberately.'),
            ('is_ready = "False"\nif is_ready:', "A non-empty string is truthy, even the text \"False\".", "Use a real bool: `is_ready = False`."),
            ("price = None\nprint(price + 5)", "None does not support arithmetic.", "Check for None or assign a numeric default before calculating."),
        ],
        debug=(
            'age = input("Your age: ")\nprint(age + 1)',
            "Your age: 24\nTraceback (most recent call last):\n  File \"main.py\", line 2, in <module>\n    print(age + 1)\nTypeError: can only concatenate str (not \"int\") to str",
            "The user typed 24, but `input()` returns the string `\"24\"`. Python refuses to add a number to text because the intent is ambiguous.",
            'Convert immediately: `age = int(input("Your age: "))`. For decimals use `float()`, and wrap the conversion in try/except when the input is untrusted.',
        ),
        practice=(
            "Ask for a product price and quantity, convert both, then print the total with two decimal places using an f-string.",
            'price_text = input("Price: ")\nquantity_text = input("Quantity: ")\n# convert, multiply, print total\n',
            ["Convert price with float() and quantity with int().", "Total is price * quantity.", "Format with `{total:.2f}`."],
            "A total such as `Total: 59.97` for price 19.99 and quantity 3.",
        ),
        summary=[
            "Core types: int, float, str, bool, None.",
            "`input()` always returns str; convert before arithmetic.",
            "`type()` reveals what you are actually holding.",
            "Invalid conversions raise ValueError — plan for them.",
        ],
        assignment=(
            "Build a BMI calculator: read weight in kilograms and height in metres, convert both with float(), compute "
            "`weight / (height ** 2)`, and print the result to one decimal place. Test with a decimal height."
        ),
        questions=[
            Q("mcq", "What is the type of the value returned by `input()`?", options=["int", "float", "str", "bool"], correct=2, explanation="`input()` always returns a string; conversion is your responsibility.", misconception="Typing digits does not make the returned value numeric.", concept="input types", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nx = \"5\"\nprint(x * 2)\n```", options=["10", "55", "5 5", "TypeError"], correct=1, explanation="Multiplying a string by 2 repeats it, producing \"55\".", misconception="String repetition is not numeric multiplication.", concept="string operations", anchor=2, difficulty="medium"),
            Q("find_error", "What error does `int(\"3.5\")` raise?", options=["TypeError", "ValueError", "SyntaxError", "No error; it returns 3"], correct=1, explanation="`int()` cannot parse decimal text, so it raises ValueError. Use `float()` or `int(float(\"3.5\"))` if truncation is intended.", misconception="int() does not round decimals automatically.", concept="type conversion", anchor=4),
            Q("short_answer", "Why does `input()` need conversion before arithmetic?", accept=["input returns a string", "because input always returns text", "input returns str", "it returns text not a number"], keywords=["string"], explanation="All user input arrives as text. Arithmetic needs numeric types, so convert with int() or float().", concept="input types", anchor=5),
            Q("true_false", "`bool(\"False\")` evaluates to False.", options=["True", "False"], correct=1, explanation="Any non-empty string is truthy, so `bool(\"False\")` is True. Parse text explicitly when it represents a boolean.", misconception="The word False inside a string is still just text.", concept="truthiness", anchor=8, difficulty="medium"),
        ],
        skills=PY,
    ),
    L(
        day=4,
        week=1,
        title="Operators and expressions",
        goal="Combine values with arithmetic, comparison and logical operators in the right order.",
        objectives=["Use arithmetic operators including // and %", "Build comparison expressions", "Combine conditions with and/or/not", "Understand precedence and parentheses"],
        concept=(
            "An **operator** combines values (operands) into a new value. Arithmetic operators compute numbers; "
            "comparison operators produce booleans; logical operators combine booleans. An **expression** is any combination "
            "that Python can evaluate to a single value."
        ),
        why=(
            "Every decision and calculation is built from operators: eligibility checks, totals, percentages, validation rules. "
            "Understanding `//`, `%` and boolean logic prevents subtle off-by-one and permission bugs later."
        ),
        real_world=(
            "Pagination uses `//` and `%` to compute pages; access control uses `and`/`not`; analytics computes conversion rates; "
            "schedulers use modulo to decide which jobs run every N minutes."
        ),
        analogy=(
            "Operators are kitchen tools. `+` mixes, `//` cuts into whole portions, `%` tells you what is left on the cutting board. "
            "Comparison operators are taste tests that answer yes or no. Logical operators are the head chef combining those answers."
        ),
        mechanics=[
            "Python evaluates parentheses first, then exponentiation, then multiplication/division, then addition/subtraction.",
            "Comparisons (`==`, `!=`, `<`, `<=`, `>`, `>=`) produce True or False.",
            "`//` is floor division; `%` is the remainder; `/` always produces a float.",
            "`and` needs both sides true; `or` needs one; `not` flips a boolean.",
            "Comparison chains such as `0 <= score <= 100` are valid Python.",
        ],
        syntax='''total = 17
count = 5
print(total / count)    # 3.4
print(total // count)   # 3
print(total % count)    # 2
score = 82
passed = score >= 75 and score <= 100
print(passed)''',
        syntax_note=(
            "`=` assigns; `==` compares. Use parentheses whenever the order is not obvious — they cost nothing and prevent bugs. "
            "`and` binds tighter than `or`, so `a or b and c` means `a or (b and c)`."
        ),
        example_title="a study-session calculator",
        example_code='''lessons = 5
minutes_per_lesson = 25
total_minutes = lessons * minutes_per_lesson
hours = total_minutes // 60
leftover = total_minutes % 60
target_met = total_minutes >= 120
print(f"{total_minutes} minutes = {hours}h {leftover}m")
print("Target met:", target_met)''',
        line_by_line=[
            "Two assignments store whole numbers.",
            "`lessons * minutes_per_lesson` multiplies to 125.",
            "`125 // 60` gives 2 completed hours.",
            "`125 % 60` gives the 5 leftover minutes.",
            "`125 >= 120` evaluates to True.",
            "The f-string combines text with the computed values.",
        ],
        output="""125 minutes = 2h 5m
Target met: True""",
        mistakes=[
            ("average = 10 / 0", "Division by zero is undefined and raises ZeroDivisionError.", "Check the denominator before dividing."),
            ("if score = 75:", "A single `=` assigns instead of comparing.", "Use `==` for comparison."),
            ("a = 5\nb = \"5\"\nprint(a == b)", "The values have different types, so equality is False.", "Convert to a common type before comparing."),
            ("passed = score >= 75 or score <= 100", "This expression is almost always True.", "Use `and` when both bounds must hold."),
        ],
        debug=(
            'correct = 8\ntotal = 10\npercentage = correct / total * 100\nprint("Score: " + percentage + "%")',
            'Traceback (most recent call last):\n  File "main.py", line 4, in <module>\n    print("Score: " + percentage + "%")\nTypeError: can only concatenate str (not "float") to str',
            "`percentage` is a float. String concatenation requires strings on both sides, and Python will not silently convert the number.",
            'Use an f-string: `print(f"Score: {percentage}%")`. This converts values for display without changing their types.',
        ),
        practice=(
            "A course has 45 study days. Given completed = 17 and daily_minutes = 120, compute remaining days, total hours planned, "
            "and whether completion is above 35%. Print all three with labels.",
            "total_days = 45\ncompleted = 17\ndaily_minutes = 120\n# compute remaining, hours, above_35\n",
            ["Remaining days uses subtraction.", "Hours = total_days * daily_minutes / 60.", "Compare completed / total_days to 0.35."],
            "Remaining days 28, 90.0 planned hours, and a True completion flag.",
        ),
        summary=[
            "`/` returns float; `//` floors; `%` gives the remainder.",
            "Comparisons produce booleans and can be chained.",
            "`and` requires both sides; `or` requires one; `not` flips.",
            "Parentheses clarify precedence and prevent logic bugs.",
        ],
        assignment=(
            "Write a salary projection: current CTC, target CTC, and monthly savings. Compute the monthly gap, the number of months "
            "needed (ceil division), and print a plan. Use `//` and `%` to express the duration in months."
        ),
        questions=[
            Q("mcq", "What is `17 % 5`?", options=["3", "2", "3.4", "12"], correct=1, explanation="17 divided by 5 is 3 remainder 2, and `%` returns the remainder.", misconception="`%` is remainder, not percentage.", concept="modulo", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nprint(7 // 2, 7 / 2)\n```", options=["3 3.5", "3.5 3", "3 3", "4 3.5"], correct=0, explanation="`//` floors to the integer 3, while `/` returns the float 3.5.", concept="division operators", anchor=2),
            Q("find_error", "Why is `if age = 18:` invalid?", options=["age must be a string", "it assigns instead of comparing", "18 is too small", "if needs parentheses"], correct=1, explanation="The condition position needs a boolean expression; a single `=` is assignment. Use `==`.", misconception="Python does allow assignment expressions with `:=`, but not bare `=` in an if condition.", concept="comparison", anchor=4),
            Q("short_answer", "When should you use `and` instead of `or`?", accept=["when both conditions must be true", "both conditions need to be true", "and requires both to be true"], keywords=["both"], explanation="`and` is true only when both sides are true; `or` is true when at least one side is true.", concept="boolean logic", anchor=5),
            Q("true_false", "`0 <= score <= 100` is valid Python.", options=["True", "False"], correct=0, explanation="Python supports chained comparisons, equivalent to `0 <= score and score <= 100`.", concept="chained comparisons", anchor=8, difficulty="medium"),
        ],
        skills=PY,
    ),
    L(
        day=5,
        week=1,
        title="Conditions: teaching your program to decide",
        goal="Write correct if/elif/else branches and understand truthiness.",
        objectives=["Write if, elif and else branches", "Indent blocks correctly", "Nest and combine conditions", "Use truthiness deliberately"],
        concept=(
            "A **conditional** runs a block of code only when a condition is true. Python checks `if` first, then each `elif` in order, "
            "and runs `else` only when nothing matched. The indented block defines what belongs to the branch."
        ),
        why=(
            "Programs must react: reject invalid input, choose a difficulty, return a different HTTP status, or route a request. "
            "Conditionals turn data into decisions, and clear branching is the difference between predictable software and mystery behaviour."
        ),
        real_world=(
            "A login endpoint checks whether a user exists, then whether the password matches, then whether the account is active. "
            "An AI router decides whether a query needs retrieval, a tool call, or a direct answer."
        ),
        analogy=(
            "A conditional is a train switch. The track splits, and exactly one path is taken based on the lever position. "
            "`elif` is another switch further down the line; `else` is the default track when no switch matches."
        ),
        mechanics=[
            "Evaluate the `if` condition to a truthy or falsy value.",
            "If true, run that block and skip the remaining branches.",
            "If false, evaluate each `elif` from top to bottom.",
            "If none match, run the `else` block.",
            "Indentation (four spaces) defines each block's boundaries.",
        ],
        syntax='''score = 82
if score >= 90:
    grade = "A"
elif score >= 75:
    grade = "B"
else:
    grade = "C"
print(grade)''',
        syntax_note=(
            "Every branch header ends with a colon. Use `elif` instead of writing many independent `if`s when the cases are mutually exclusive. "
            "Empty values, 0, None, empty collections and False are falsy; most other values are truthy."
        ),
        example_title="a study-plan decision",
        example_code='''hours = 7
completed_lessons = 12

if hours >= 10 and completed_lessons >= 10:
    status = "On track for the weekly goal"
elif hours >= 5:
    status = "Making progress — add one more session"
else:
    status = "Start with a 25-minute focused session"

print(status)''',
        line_by_line=[
            "Two variables hold the inputs.",
            "The first condition requires both the hours and lesson counts to meet their thresholds.",
            "If true, the first indented block assigns the on-track message and the rest is skipped.",
            "Otherwise, the `elif` is evaluated: at least five hours.",
            "If neither matches, the `else` block gives a gentle, concrete next action.",
            "Exactly one message is printed.",
        ],
        output="Making progress — add one more session",
        mistakes=[
            ("if score > 75:\nprint(\"pass\")", "The body is not indented, so Python raises IndentationError.", "Indent the body four spaces."),
            ("if score > 90:\n    ...\nelif score > 75:\n    ...\nif score > 60:\n    ...", "The final independent if also runs after a match.", "Use `elif` for mutually exclusive cases."),
            ("if score == 0 or 1:", "The second operand is the literal 1, not a comparison.", "Write `if score == 0 or score == 1:` or `if score in (0, 1):`."),
            ("if name:", "An empty string is falsy, but this may hide missing input.", "Be explicit when validating: `if name.strip():`."),
        ],
        debug=(
            'score = 82\nif score >= 75:\nprint("Passed")',
            'File "main.py", line 3\n    print("Passed")\n    ^\nIndentationError: expected an indented block after \'if\' statement on line 2',
            "The `if` line ends with a colon, which promises an indented block. The next line starts at column zero, so the block is empty from Python's perspective.",
            "Indent the print by four spaces. Keep all statements that belong to the branch at the same indentation level.",
        ),
        practice=(
            "Classify a study day: given `minutes` and `focus_score` (0–100), print 'Deep work' if minutes >= 90 and score >= 70, "
            "'Solid' if minutes >= 45, otherwise 'Restart small'. Test all three branches by changing the values.",
            "minutes = 95\nfocus_score = 64\n# write the three-branch decision\n",
            ["First branch needs both conditions with and.", "Use elif for the middle case.", "Always include an else fallback."],
            "With the given values, the output should be 'Solid'.",
        ),
        summary=[
            "Python runs the first matching branch and skips the rest.",
            "Indentation defines blocks; four spaces is the convention.",
            "`elif` expresses mutually exclusive cases; `else` is the fallback.",
            "Truthiness shortcuts exist, but explicit checks are safer for validation.",
        ],
        assignment=(
            "Write a study-plan classifier with three inputs: available minutes, current streak, and whether today is Sunday. "
            "Sundays must always produce a rest message and never a guilt message. Otherwise choose deep work, a short session, or a restart."
        ),
        questions=[
            Q("mcq", "What is printed when score = 82?\n\n```python\nif score >= 90:\n    print(\"A\")\nelif score >= 75:\n    print(\"B\")\nelse:\n    print(\"C\")\n```", options=["A", "B", "C", "Nothing"], correct=1, explanation="82 fails the first condition and matches the `elif`, so B prints and the else is skipped.", concept="if/elif", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nx = 0\nif x:\n    print(\"truthy\")\nelse:\n    print(\"falsy\")\n```", options=["truthy", "falsy", "0", "Error"], correct=1, explanation="Zero is falsy, so the else branch runs.", misconception="The number 0 is a valid value but evaluates to False in a condition.", concept="truthiness", anchor=2),
            Q("find_error", "Which line is wrong?\n\n```python\nif score >= 75\n    print(\"pass\")\n```", options=["Line 1: missing colon", "Line 2: wrong indentation", "Both lines", "No error"], correct=0, explanation="Branch headers must end with a colon. Line 2's indentation is correct.", concept="syntax", anchor=4),
            Q("short_answer", "Why is `elif` better than a second independent `if` for mutually exclusive cases?", accept=["elif stops after the first match", "only one branch runs", "elif is mutually exclusive", "a second if can also run"], keywords=["one", "branch"], explanation="`elif` is skipped once an earlier branch matches, guaranteeing exactly one branch runs. Independent ifs can all run.", concept="branching", anchor=5, difficulty="medium"),
            Q("true_false", "A block is defined by indentation in Python.", options=["True", "False"], correct=0, explanation="Python uses indentation instead of braces to group statements into blocks.", concept="indentation", anchor=8),
        ],
        skills=PY,
    ),
    L(
        day=6,
        week=1,
        title="Week 1 build: a resilient study calculator",
        goal="Combine input, types, operators and conditions into one small program, then debug it.",
        objectives=["Plan a small program before coding", "Combine input, conversion and branching", "Validate user input", "Debug a multi-line program systematically"],
        concept=(
            "A complete beginner program is a **pipeline**: collect input, convert and validate it, compute a result, then present it. "
            "This week you learned each stage separately. A pipeline connects them so data flows in one direction with clear checkpoints."
        ),
        why=(
            "Real features are pipelines, not isolated syntax. Building one end to end reveals where assumptions break — usually at the boundary "
            "where text input becomes a number, or where an unexpected value skips a branch."
        ),
        real_world=(
            "Every API endpoint follows the same shape: parse the request, validate it, perform the domain logic, serialize the response. "
            "The study calculator is a miniature version of the same architecture."
        ),
        analogy=(
            "Think of airport security: check-in (input), passport check (validation), security scan (computation), and boarding (output). "
            "If one checkpoint fails, the traveller does not proceed silently — a clear message is produced."
        ),
        mechanics=[
            "Collect raw input as strings.",
            "Convert each value, handling invalid input with try/except.",
            "Validate ranges and relationships (for example, minutes cannot be negative).",
            "Compute the result with clear intermediate variables.",
            "Choose the message with conditionals.",
            "Print a concise result that includes the key inputs so it can be verified.",
        ],
        syntax='''raw = input("Minutes studied: ")
try:
    minutes = int(raw)
except ValueError:
    print("Please enter a whole number.")
else:
    print(f"You studied {minutes} minutes.")''',
        syntax_note=(
            "`try/except/else` separates the risky conversion from the success path. You will study exceptions properly in Week 3; "
            "for now, understand that the risky line goes in `try` and recovery goes in `except`."
        ),
        example_title="weekly goal calculator",
        example_code='''minutes_text = "310"
target_hours = 10

try:
    minutes = int(minutes_text)
except ValueError:
    print("Invalid minutes")
else:
    hours = minutes / 60
    remaining = max(0, target_hours - hours)
    if hours >= target_hours:
        print(f"Goal reached: {hours:.1f} hours")
    else:
        print(f"{hours:.1f} hours done. {remaining:.1f} hours to go.")''',
        line_by_line=[
            "The raw input is a string on purpose, so conversion is explicit.",
            "`int(minutes_text)` runs inside try; a bad value jumps to except.",
            "On success, the else block computes hours.",
            "`max(0, ...)` prevents a negative remaining value.",
            "The conditional chooses between a reached and in-progress message.",
            "Both messages format the float to one decimal place.",
        ],
        output="5.2 hours done. 4.8 hours to go.",
        example_note="Predict what changes if `minutes_text = \"600\"`: the first branch prints `Goal reached: 10.0 hours`.",
        mistakes=[
            ('minutes = int(input("Minutes: "))', "Invalid text raises ValueError with no recovery.", "Wrap the conversion in try/except and show a useful message."),
            ("remaining = 10 - hours", "The remaining value can go negative after beating the goal.", "Clamp with `max(0, ...)` if the UI should never show negatives."),
            ("hours = minutes // 60", "Floor division discards minutes you may want for the display.", "Use `/` for a precise value and format at display time."),
            ("Printing every branch", "Independent ifs can print multiple contradictory messages.", "Use if/elif/else so exactly one outcome is shown."),
        ],
        debug=(
            'minutes = int(input("Minutes: "))\nhours = minutes / 60\nif hours > 10\n    print("Goal reached")',
            'File "main.py", line 3\n    if hours > 10\n                 ^\nSyntaxError: expected \':\'',
            "The if header is missing a colon. Python stops before running anything because the program cannot be parsed.",
            'Add the colon: `if hours > 10:`. Then check that the print line is indented. When debugging, fix the first syntax error and rerun — later errors may disappear.',
        ),
        practice=(
            "Build the weekly study calculator. Ask for minutes studied, convert safely, compute hours, and print one of three messages: "
            "goal reached (>=10h), halfway there (>=5h), or keep going. Print a clear validation error for non-numeric input.",
            'raw = input("Minutes studied this week: ")\n# validate, compute, and print exactly one outcome\n',
            ["Use try/except around int(raw).", "Use only one if/elif/else chain.", "Format hours with :.1f."],
            "A single clear message, or a clear validation message when the input is not a number.",
        ),
        summary=[
            "A feature is a pipeline: input → validate → compute → present.",
            "Validate at the boundary, not deep inside the calculation.",
            "Format values for humans at the end.",
            "Fix the first error, rerun, and repeat.",
        ],
        assignment=(
            "Extend the calculator: also read completed lessons (0–45) and compute completion percentage. Reject out-of-range values. "
            "Print a plan that names the next lesson and the remaining study days. Keep the output to three lines or fewer."
        ),
        questions=[
            Q("mcq", "Where should run-time validation of a numeric input happen?", options=["At the end, after calculating", "At the input boundary", "Only in the database", "Never; Python handles it"], correct=1, explanation="Validate immediately after collecting raw input, before invalid data flows into calculations.", concept="validation", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nminutes = 600\nhours = minutes / 60\nprint(f\"{hours:.1f}\")\n```", options=["10", "10.0", "600", "10.00"], correct=1, explanation="The format spec `.1f` produces exactly one decimal digit, so 10.0.", concept="formatting", anchor=2),
            Q("find_error", "What is wrong with using three independent `if` statements for goal reached / halfway / keep going?", options=["They are slower", "More than one branch can print", "if cannot compare floats", "Nothing"], correct=1, explanation="Independent conditions can all be true (or produce contradictory messages). Use if/elif/else for mutually exclusive outcomes.", concept="branching", anchor=4),
            Q("short_answer", "Why do we keep the raw input as a string before converting?", accept=["so invalid input can be handled", "to validate before converting", "because input returns text anyway", "to catch value errors"], keywords=["valid", "error"], explanation="Keeping the raw value lets us validate and show a useful error instead of crashing during conversion.", concept="validation", anchor=5, difficulty="medium"),
            Q("true_false", "A program should print exactly one final outcome for mutually exclusive states.", options=["True", "False"], correct=0, explanation="Mutually exclusive outcomes belong in one if/elif/else chain so the user gets one consistent message.", concept="branching", anchor=8),
        ],
        skills=PY,
    ),
]
