from .schema import L, Q

PY = ["Python"]

DAYS = [
    L(
        day=7,
        week=2,
        title="For loops: repeating work without repeating code",
        goal="Iterate over sequences and ranges, and use enumerate for readable output.",
        objectives=["Loop over lists and strings", "Use range() correctly", "Use enumerate() and zip()", "Trace loop variables and totals"],
        concept=(
            "A **for loop** runs the same block once for each item in an iterable. An iterable is anything Python can walk through: "
            "a list, string, tuple, dictionary or the sequence produced by `range()`. On each pass, the loop variable is bound to the next item."
        ),
        why=(
            "Loops remove duplication and make programs scale. Instead of writing 45 lesson checks by hand, you write one loop that "
            "processes every lesson. Loops also sit at the heart of data processing, model training and retrieval."
        ),
        real_world=(
            "A RAG ingestion job loops over document chunks, embeds each one and stores it. An analytics job loops over events to compute totals. "
            "A model trains for many epochs using a loop over batches."
        ),
        analogy=(
            "A for loop is a conveyor belt. The belt carries one item at a time to the same worker. "
            "The worker performs the same action on each item; the loop variable is the item currently on the belt."
        ),
        mechanics=[
            "Python asks the iterable for its next item.",
            "It assigns that item to the loop variable.",
            "The indented body runs.",
            "It repeats until the iterable has no more items.",
            "When the loop ends, execution continues after the loop block.",
        ],
        syntax='''for number in range(1, 4):
    print(number)
# 1
# 2
# 3''',
        syntax_note=(
            "`range(stop)` starts at 0 and excludes stop. `range(start, stop)` includes start and excludes stop. "
            "`range(start, stop, step)` adds a step. A colon and indentation are mandatory."
        ),
        example_title="numbering a study plan",
        example_code='''topics = ["variables", "loops", "functions", "files"]
total_xp = 0

for index, topic in enumerate(topics, start=1):
    xp = 20
    total_xp = total_xp + xp
    print(f"{index}. {topic} (+{xp} XP)")

print("Total XP:", total_xp)''',
        line_by_line=[
            "`topics` is a list with four string items.",
            "`total_xp = 0` creates an accumulator before the loop.",
            "`enumerate(topics, start=1)` yields pairs: (1, 'variables'), (2, 'loops'), and so on.",
            "`index, topic` unpacks each pair into two names.",
            "Inside the body, XP is added to the running total on every pass.",
            "After the loop ends, the final total is printed once.",
        ],
        output="""1. variables (+20 XP)
2. loops (+20 XP)
3. functions (+20 XP)
4. files (+20 XP)
Total XP: 80""",
        mistakes=[
            ("for i in range(3):\nprint(i)", "The body is not indented, so it is not part of the loop and Python raises IndentationError.", "Indent the body four spaces."),
            ("for i in range(5):\n    print(i)\n    i = i + 1", "Changing the loop variable does not skip iterations; the next value still comes from range.", "Use step or a different range, not manual mutation."),
            ("print(total)\nfor x in items:\n    total += x", "The total is printed before the loop has accumulated anything.", "Initialise before the loop and print after it."),
            ("for i in range(1, 5):\n    print(i)", "The developer expects 5 but range excludes the stop value.", "Use `range(1, 6)` to include 5."),
        ],
        debug=(
            'scores = [70, 80, 90]\ntotal = 0\nfor score in scores:\ntotal = total + score\nprint(total)',
            'File "main.py", line 4\n    total = total + score\n    ^\nIndentationError: expected an indented block after \'for\' statement on line 3',
            "The loop header on line 3 ends with a colon and promises an indented body. Line 4 is aligned with the header, so the loop body is empty.",
            "Indent `total = total + score` by four spaces. The `print` should be outside the loop at column zero, so it runs once after accumulation.",
        ),
        practice=(
            "Given `daily_minutes = [90, 45, 120, 60, 0, 110, 30]`, loop through it and print only the days with at least 60 minutes, "
            "numbered from 1. Then print the total minutes.",
            "daily_minutes = [90, 45, 120, 60, 0, 110, 30]\n# loop and print qualifying days\n",
            ["Use enumerate with start=1.", "Use an if inside the loop.", "Keep a total accumulator outside the loop."],
            "Days 1, 3, 4 and 6 printed with their minutes, followed by total 395.",
        ),
        summary=[
            "`for` visits each item of an iterable once.",
            "`range(start, stop)` excludes stop.",
            "Accumulators are created before the loop and read after it.",
            "`enumerate` provides a counter without manual bookkeeping.",
        ],
        assignment=(
            "Build a weekly study report: loop over seven daily minute values, skip zero days, print each study day with its number, "
            "and finish with the total hours rounded to one decimal place."
        ),
        questions=[
            Q("mcq", "What sequence does `range(3)` produce?", options=["1, 2, 3", "0, 1, 2", "0, 1, 2, 3", "3"], correct=1, explanation="`range(3)` starts at 0 and stops before 3, producing 0, 1, 2.", concept="range", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\ntotal = 0\nfor n in [2, 4, 6]:\n    total += n\nprint(total)\n```", options=["6", "12", "246", "0"], correct=1, explanation="The accumulator adds each value: 0 + 2 + 4 + 6 = 12.", concept="loop accumulation", anchor=2),
            Q("find_error", "Why does this fail?\n\n```python\nfor i in range(3)\n    print(i)\n```", options=["range needs three arguments", "the loop header is missing a colon", "print cannot be in a loop", "i is undefined"], correct=1, explanation="For-loop headers end with a colon. Without it, Python raises SyntaxError.", concept="loop syntax", anchor=4),
            Q("short_answer", "Why is a loop better than copying the same print statement 45 times?", accept=["a loop avoids duplication", "it is reusable and easier to maintain", "less code and easier to change", "it scales"], keywords=["repeat", "maintain"], explanation="A loop expresses the repetition once, so changes and correctness are managed in one place rather than 45.", concept="loops", anchor=5),
            Q("true_false", "`range(5)` includes the number 5.", options=["True", "False"], correct=1, explanation="The stop value is exclusive, so range(5) stops at 4. Use range(6) to include 5.", concept="range", anchor=8),
        ],
        skills=PY,
    ),
    L(
        day=8,
        week=2,
        title="While loops, nesting and loop control",
        goal="Use while loops safely and control loops with break and continue.",
        objectives=["Write a while loop that terminates", "Use break and continue intentionally", "Build nested loops for grids", "Avoid infinite loops"],
        concept=(
            "A **while loop** repeats while a condition remains true. It is the right tool when you do not know the number of iterations in advance, "
            "such as waiting for valid input. `break` exits the loop immediately; `continue` skips to the next iteration. "
            "**Nested loops** place one loop inside another, useful for grids and combinations."
        ),
        why=(
            "Retry logic, menus, pagination and agent loops all depend on while-style repetition. But a while loop can run forever if the condition "
            "never changes, which is why understanding termination is a professional skill."
        ),
        real_world=(
            "An LLM agent loop continues until it produces a final answer or reaches a step limit. A retry loop waits for an API to recover. "
            "A rate limiter checks whether the quota has reset. All are while loops with explicit exit conditions."
        ),
        analogy=(
            "A while loop is a revolving door that keeps turning while the sign says OPEN. `break` is the emergency stop. "
            "`continue` lets the current visitor skip ahead while the door keeps turning. Nested loops are two revolving doors in sequence — "
            "for every rotation of the outer door, the inner door completes all its rotations."
        ),
        mechanics=[
            "Evaluate the while condition before the first iteration.",
            "If true, run the body.",
            "Something in the body must eventually make the condition false.",
            "`break` leaves the nearest enclosing loop immediately.",
            "`continue` jumps to the next condition check, skipping the rest of the body.",
        ],
        syntax='''count = 3
while count > 0:
    print(count)
    count -= 1
print("Lift off")''',
        syntax_note=(
            "`count -= 1` is shorthand for `count = count - 1`. Always identify the variable that drives the condition and confirm it changes. "
            "`break` and `continue` affect only the innermost loop."
        ),
        example_title="a multiplication grid with an early exit",
        example_code='''for row in range(1, 4):
    for column in range(1, 4):
        if row * column > 6:
            break
        print(f"{row}x{column}={row * column}", end="  ")
    print()

attempts = 0
while attempts < 3:
    attempts += 1
    if attempts == 2:
        continue
    print("Attempt", attempts)''',
        line_by_line=[
            "The outer loop selects rows 1, 2 and 3.",
            "The inner loop selects columns 1, 2 and 3 for each row.",
            "When the product exceeds 6, `break` exits only the inner loop.",
            "The formatted product is printed without a newline until the row ends.",
            "`print()` after the inner loop starts a new line for the next row.",
            "The while loop increments attempts before deciding to skip; without the increment it would never terminate.",
        ],
        output="""1x1=1  1x2=2  1x3=3  
2x1=2  2x2=4  2x3=6  
3x1=3  3x2=6  
Attempt 1
Attempt 3""",
        mistakes=[
            ("while count > 0:\n    print(count)", "The condition never changes, so the loop runs forever.", "Update the controlling variable inside the loop."),
            ("while attempts < 3:\n    if bad:\n        continue\n    attempts += 1", "The increment is after continue, so a bad attempt skips it forever.", "Increment before any continue, or restructure the loop."),
            ("break", "Used outside a loop, break is a syntax error.", "Place break inside the loop whose behaviour you want to stop."),
            ("nested break", "A break inside the inner loop does not exit the outer loop.", "Use a flag or refactor into a function with return."),
        ],
        debug=(
            'count = 5\nwhile count > 0:\n    print(count)',
            "5\n5\n5\n... (repeats until the execution time limit)",
            "The condition depends on count, but count is never changed inside the loop. The loop is logically infinite even though the syntax is valid.",
            "Add `count -= 1` inside the body. A useful habit: whenever you write `while`, immediately write the line that moves the loop toward termination.",
        ),
        practice=(
            "Simulate three login attempts. Start with attempts = 0 and a list of passwords; loop while attempts < 3, "
            "print the attempt number, and break with 'Access granted' when the password is 'python123'. Otherwise print 'Denied' after three failures.",
            "passwords = [\"hello\", \"python123\", \"extra\"]\nattempts = 0\n# write the while loop\n",
            ["Increment attempts at the start of each pass.", "Use break on success.", "Use an else on the while loop or a flag for the failure message."],
            "Attempts 1 and 2 printed, then 'Access granted'; no third attempt.",
        ),
        summary=[
            "Use while when the number of iterations is unknown.",
            "Every while loop needs a termination path.",
            "`break` exits; `continue` skips the rest of the current pass.",
            "Nested loops multiply the work: outer iterations × inner iterations.",
        ],
        assignment=(
            "Write a number-guessing simulation without input(): use a target number and a list of guesses. Loop with a while condition, "
            "break on the correct guess, skip duplicates with continue, and print whether the target was found and in how many attempts."
        ),
        questions=[
            Q("mcq", "What is the minimum change needed to make `while count > 0: print(count)` terminate?", options=["Add a break after print", "Change the condition to True", "Decrease count inside the loop", "Use a for loop instead"], correct=2, explanation="The variable in the condition must eventually make the condition false. Decrement count inside the loop.", concept="loop termination", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nfor i in range(5):\n    if i == 2:\n        continue\n    print(i, end=\" \")\n```", options=["0 1 2 3 4", "0 1 3 4", "0 1", "2"], correct=1, explanation="`continue` skips only the print for i = 2, so the others appear separated by spaces.", concept="loop control", anchor=2),
            Q("find_error", "What is wrong with this loop?\n\n```python\nattempts = 0\nwhile attempts < 3:\n    if attempts == 1:\n        continue\n    attempts += 1\n```", options=["continue is invalid in a while", "attempts never increments on the second pass", "the condition is wrong", "nothing is wrong"], correct=1, explanation="On attempts == 1, continue skips the increment, so the loop is stuck at 1 forever.", concept="continue", anchor=4, difficulty="medium"),
            Q("short_answer", "When is a while loop a better choice than a for loop?", accept=["when the number of iterations is unknown", "when you do not know how many times to repeat", "until a condition changes", "for retry or menu loops"], keywords=["unknown", "condition"], explanation="Use while when repetition depends on a condition rather than a known collection or count.", concept="loop choice", anchor=5, difficulty="medium"),
            Q("true_false", "A break inside a nested inner loop also exits the outer loop.", options=["True", "False"], correct=1, explanation="break exits only the nearest enclosing loop. Use a flag or return from a function to exit both.", concept="nested loops", anchor=8, difficulty="medium"),
        ],
        skills=PY,
    ),
    L(
        day=9,
        week=2,
        title="Strings: cleaning and inspecting text",
        goal="Index, slice and transform strings, and prepare messy text for AI pipelines.",
        objectives=["Index and slice strings", "Use core string methods", "Split and join text", "Explain string immutability"],
        concept=(
            "A **string** is an ordered sequence of characters. Each character has an index starting at 0, and slices extract a substring. "
            "Strings are **immutable**: methods return new strings rather than changing the original. This matters constantly in AI work, "
            "where user queries and document text must be cleaned before embedding."
        ),
        why=(
            "Text is the primary interface of LLM applications. Cleaning whitespace, normalising case, splitting sentences and removing noise "
            "are the first steps of any retrieval pipeline. A small string bug can change an embedding completely."
        ),
        real_world=(
            "A RAG system strips PDF artefacts, normalises whitespace, splits documents into chunks, and trims user queries. "
            "A chatbot lowercases commands and validates non-empty input before calling an expensive model."
        ),
        analogy=(
            "A string is a row of labelled lockers. Each locker holds one character and has a number, starting at zero. "
            "A slice is a range of lockers. Methods are services that read the lockers and deliver a **new** row — the original labels never move."
        ),
        mechanics=[
            "Positive indexes count from the left starting at 0; negative indexes count from the right starting at -1.",
            "Slicing uses `text[start:stop]` and excludes stop; step adds `text[start:stop:step]`.",
            "Search methods such as `find` return an index or -1.",
            "Transformation methods such as `lower`, `strip`, `replace` return new strings.",
            "`split()` turns text into a list; `join()` turns a list into text.",
        ],
        syntax='''query = "   What Is RAG?   "
clean = query.strip().lower()
print(clean)
print(clean[0:4])
print(clean.split())
print("-".join(["rag", "pipeline"]))''',
        syntax_note=(
            "Method calls chain left to right. `strip()` removes whitespace from both ends; it does not remove internal spaces. "
            "Remember that `clean.upper()` on its own discards the result — you must assign or use it."
        ),
        example_title="preparing a user query for retrieval",
        example_code='''raw_query = "  How do Embeddings   work?  "
query = raw_query.strip().lower()
words = query.split()
print("Clean query:", query)
print("Word count:", len(words))
print("First word:", words[0].capitalize())
print("Contains 'embedding':", "embedding" in query)
print("Preview:", query[:20] + "...")''',
        line_by_line=[
            "The raw query contains leading, trailing and repeated internal spaces.",
            "`strip()` removes the outer spaces; `lower()` normalises case, returning a new string.",
            "`split()` with no argument splits on any whitespace and collapses repeats into clean words.",
            "`len(words)` counts the resulting words.",
            "`capitalize()` formats only the display copy; the list still contains lowercase text.",
            "`in` performs a case-sensitive substring check against the already-lowercased query.",
            "Slicing `[:20]` takes the first twenty characters.",
        ],
        output="""Clean query: how do embeddings   work?
Word count: 4
First word: How
Contains 'embedding': True
Preview: how do embeddings   ...""",
        mistakes=[
            ("query.upper()\nprint(query)", "The method returns a new string; the original is unchanged.", "Assign the result: `query = query.upper()`."),
            ('text[0] = "H"', "Strings are immutable; item assignment raises TypeError.", "Build a new string with slicing or replace()."),
            ("len(text) == text[10]", "Index 10 requires length at least 11; the last valid index is len - 1.", "Check `len(text) > 10` before indexing."),
            ('" ".join(["a", "b"])', "This is correct, but `list.join()` is not — join belongs to the separator.", "Call join on the separator string."),
        ],
        debug=(
            'name = "Ada Lovelace"\nname[0] = "E"\nprint(name)',
            'Traceback (most recent call last):\n  File "main.py", line 2, in <module>\n    name[0] = "E"\nTypeError: \'str\' object does not support item assignment',
            "The code tries to mutate one character of a string in place. Python strings are immutable by design, so this is forbidden.",
            'Create a new string: `name = "E" + name[1:]`, or use `name = name.replace("Ada", "Eda")`. Immutability makes strings safe to share and hash.',
        ),
        practice=(
            "Clean a list of messy tags: strip and lowercase each tag, remove empty strings, remove duplicates, and print them joined by `, ` in alphabetical order.",
            'tags = [\"  RAG \", \"Python\", \"rag\", \"  \", \"Embeddings\"]\n# clean, deduplicate, sort, join\n',
            ["Use a loop or a set comprehension.", "Check truthiness after strip to drop empties.", "sorted() returns a new list."],
            "`embeddings, python, rag` on one line.",
        ),
        summary=[
            "Indexes start at 0; -1 is the last character.",
            "Slices exclude the stop index.",
            "Strings are immutable; methods return new values.",
            "`split` and `join` convert between text and lists.",
        ],
        assignment=(
            "Write a query normaliser: trim, lowercase, collapse whitespace, remove punctuation from the ends, and count words. "
            "Then print the clean query and a `tokens` list. Test it on a query containing extra spaces and a question mark."
        ),
        questions=[
            Q("mcq", "What is `\"Python\"[1:4]`?", options=["Pyt", "yth", "ytho", "tho"], correct=1, explanation="Start at index 1 (y) and stop before index 4, giving y, t, h.", concept="slicing", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\ns = \" AI \"\nprint(len(s.strip()))\n```", options=["4", "3", "2", "1"], correct=2, explanation="`strip()` removes the spaces, leaving 'AI', whose length is 2.", concept="string methods", anchor=2),
            Q("find_error", "Why does `s[0] = \"H\"` fail for a string?", options=["index 0 is reserved", "strings are immutable", "you need append()", "s must be lowercase"], correct=1, explanation="Strings do not support item assignment. Build a new string instead.", concept="immutability", anchor=4),
            Q("short_answer", "What is the difference between `split()` and `join()`?", accept=["split turns text into a list", "join turns a list into text", "split breaks text apart and join combines parts", "split makes a list, join makes a string"], keywords=["list"], explanation="`split` breaks a string into a list of parts; `join` combines an iterable of strings into one string.", concept="text conversion", anchor=5, difficulty="medium"),
            Q("true_false", "Calling `text.upper()` changes the original string in place.", options=["True", "False"], correct=1, explanation="Methods return new strings. Assign the result if you want to keep it.", concept="immutability", anchor=8),
        ],
        skills=PY,
    ),
    L(
        day=10,
        week=2,
        title="Lists: ordered, changeable collections",
        goal="Store multiple values, modify them safely, and avoid aliasing bugs.",
        objectives=["Create and index lists", "Use append, insert, remove and pop", "Slice and copy lists", "Choose between sort and sorted"],
        concept=(
            "A **list** is an ordered, mutable sequence. It can hold values of different types and allows duplicates. "
            "Lists are how Python represents collections that change: a queue of submissions, a set of retrieved chunks, a history of messages."
        ),
        why=(
            "Almost every dataset is a sequence. Lists let you accumulate results, iterate in order, and pass collections between functions. "
            "Understanding mutation and copying prevents some of the most confusing bugs in Python."
        ),
        real_world=(
            "FastAPI returns a list of lessons. A retriever returns a ranked list of chunks. A training loop iterates over batches. "
            "Chat history is maintained as a list of message dictionaries."
        ),
        analogy=(
            "A list is a numbered shelf. You can place, replace or remove items, and the shelf keeps its order. "
            "Two names pointing at the same shelf see each other's changes — a copy is a second shelf with duplicated items."
        ),
        mechanics=[
            "Create with square brackets and commas: `[1, 2, 3]`.",
            "Index with `items[0]`; negative indexes count from the end.",
            "Mutating methods change the list in place and usually return None.",
            "Slicing returns a new list; `list.copy()` makes a shallow copy.",
            "`sort()` mutates, while `sorted()` returns a new sorted list.",
        ],
        syntax='''scores = [72, 88, 95]
scores.append(81)
scores.sort(reverse=True)
print(scores)
print(scores[0], scores[-1])
print(scores[:2])''',
        syntax_note=(
            "`append(x)` adds one item; `extend(iterable)` adds many; `insert(i, x)` inserts at a position. "
            "`pop()` removes and returns the last item. `remove(x)` deletes the first matching value and raises ValueError if absent."
        ),
        example_title="tracking XP without losing history",
        example_code='''xp_events = [20, 10, 15]
weekly = xp_events.copy()
weekly.append(30)
print("Original:", xp_events)
print("Copy:", weekly)
print("Total XP:", sum(weekly))
print("Best session:", max(weekly))
print("First two:", weekly[:2])''',
        line_by_line=[
            "The list stores three XP events in order.",
            "`copy()` creates a separate shallow copy so appending does not affect the original.",
            "The new XP is appended only to the copy.",
            "`sum` adds all values in the list.",
            "`max` finds the largest value.",
            "Slicing `[:2]` returns a new list with the first two events.",
        ],
        output="""Original: [20, 10, 15]
Copy: [20, 10, 15, 30]
Total XP: 75
Best session: 30
First two: [20, 10]""",
        mistakes=[
            ("items = [1, 2]\nitems.append([3, 4])\n# items is [1, 2, [3, 4]]", "append adds one object, not its items.", "Use `extend([3, 4])` to add individual items."),
            ("sorted_list = scores.sort()", "sort() mutates and returns None, so sorted_list becomes None.", "Use `sorted(scores)` or ignore the return value of sort()."),
            ("b = a\nb.append(4)", "Both names reference the same list; the change is visible through a.", "Use `b = a.copy()` or `b = list(a)`."),
            ("items.remove(7)", "remove raises ValueError when the value is absent.", "Check `if 7 in items:` or use a filtered list."),
        ],
        debug=(
            'scores = [90, 70, 80]\nhigh_scores = scores.sort()\nprint(high_scores)',
            "None",
            "`sort()` sorts the list in place and returns None. Assigning its return value stores None, not the sorted list. This is a common and silent bug.",
            "Either `scores.sort()` and then use `scores`, or `high_scores = sorted(scores)`. The latter leaves the original list untouched.",
        ),
        practice=(
            "Given a list of submitted scores, remove scores below 50, sort the rest descending, and print the top three. "
            "Do not mutate the original list.",
            "scores = [45, 88, 72, 95, 50, 61, 39]\n# build a filtered sorted copy and print top three\n",
            ["Use a list comprehension with a condition.", "Use sorted(..., reverse=True).", "Slice the first three."],
            "`[95, 88, 72]` while the original scores list is unchanged.",
        ),
        summary=[
            "Lists are ordered and mutable, and may contain duplicates.",
            "Mutating methods often return None.",
            "Assignment aliases a list; copy explicitly when independence is needed.",
            "`sort` mutates; `sorted` returns a new list.",
        ],
        assignment=(
            "Build an XP history manager: start with a list, append three events, remove the smallest event, print the sorted history and the average XP. "
            "Then prove that a copy is independent by modifying it and printing both lists."
        ),
        questions=[
            Q("mcq", "What does `items.append(5)` return?", options=["The new list", "5", "None", "The length"], correct=2, explanation="append mutates in place and returns None. This is why `x = items.append(5)` sets x to None.", concept="list mutation", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\na = [1, 2]\nb = a\nb.append(3)\nprint(a)\n```", options=["[1, 2]", "[1, 2, 3]", "[3]", "Error"], correct=1, explanation="a and b reference the same list, so appending through b changes the list seen through a.", concept="aliasing", anchor=2, difficulty="medium"),
            Q("find_error", "What is the bug?\n\n```python\nresult = nums.sort()\nprint(result)\n```", options=["sort needs an argument", "sort returns None", "nums cannot be sorted", "print is wrong"], correct=1, explanation="sort mutates in place and returns None, so result is None. Use sorted(nums).", concept="sort vs sorted", anchor=4),
            Q("short_answer", "Why can assigning one list to another name be dangerous?", accept=["both names point to the same list", "it creates an alias not a copy", "changes through one are visible through the other", "they share the same object"], keywords=["same", "copy"], explanation="Assignment copies the reference, not the list. Mutations are visible through every name pointing at that object.", concept="aliasing", anchor=5, difficulty="medium"),
            Q("true_false", "`sorted(nums)` modifies nums in place.", options=["True", "False"], correct=1, explanation="sorted returns a new list; sort modifies in place.", concept="sort vs sorted", anchor=8),
        ],
        skills=PY,
    ),
    L(
        day=11,
        week=2,
        title="Tuples and sets: fixed records and uniqueness",
        goal="Choose the right collection for immutable records and membership checks.",
        objectives=["Create and unpack tuples", "Explain tuple immutability", "Use sets for deduplication", "Perform set operations"],
        concept=(
            "A **tuple** is an ordered, immutable sequence, ideal for fixed groups such as coordinates or a (status, payload) pair. "
            "A **set** is an unordered collection of unique values with very fast membership checks. Choosing the right structure makes "
            "intent obvious and code faster."
        ),
        why=(
            "Not every collection should be mutable. Tuples protect fixed data and can be dictionary keys. Sets eliminate duplicates and answer "
            "`in` questions in near-constant time, which is essential when checking permissions, tags or retrieved document ids."
        ),
        real_world=(
            "API routes return `(status_code, body)` tuples. Database rows are tuples. Permission systems store role names in sets. "
            "Retrieval de-duplicates chunk ids with a set before ranking."
        ),
        analogy=(
            "A tuple is a sealed envelope with a fixed list of contents — you can read it, but not swap an item. "
            "A set is a guest list at a door: a name is either on the list or not, and writing the same name twice does not give two entries."
        ),
        mechanics=[
            "Tuples use parentheses: `(x, y)`. A one-item tuple needs a trailing comma.",
            "Unpacking assigns tuple elements to names in one line.",
            "Sets use braces or `set()`. `{}` alone is an empty dict, not a set.",
            "Sets automatically discard duplicates and have no reliable order.",
            "Set operations include union `|`, intersection `&`, difference `-` and symmetric difference `^`.",
        ],
        syntax='''point = (3, 5)
x, y = point
roles = {"student", "admin", "student"}
print(x, y, roles)
print("admin" in roles)''',
        syntax_note=(
            "Use a list when order and mutation matter, a tuple for a fixed record, and a set for uniqueness or fast membership. "
            "Sets cannot be indexed because they are unordered."
        ),
        example_title="de-duplicating skills from several lessons",
        example_code='''lesson_skills = [
    ("Python", "DSA"),
    ("Python", "SQL"),
    ("SQL", "Backend"),
]
unique_skills = set()
for pair in lesson_skills:
    unique_skills.update(pair)

print(sorted(unique_skills))
print("Python" in unique_skills)
first, second = lesson_skills[0]
print(f"First pair: {first} + {second}")''',
        line_by_line=[
            "The outer list holds tuples, one per lesson.",
            "An empty set is created to collect unique values.",
            "`update(pair)` adds both tuple items to the set; duplicates are ignored.",
            "`sorted` provides deterministic display order, because set order is not guaranteed.",
            "Membership is an O(1)-average check.",
            "Tuple unpacking assigns the two items to named variables.",
        ],
        output="""['Backend', 'DSA', 'Python', 'SQL']
True
First pair: Python + DSA""",
        mistakes=[
            ("point = (3)", "Parentheses around a single value do not create a tuple; this is just an int.", "Use `(3,)` with a trailing comma."),
            ('values = {}\nvalues.add(1)', "`{}` creates a dict, which has no add method.", "Use `set()` for an empty set."),
            ("roles[0]", "Sets are unordered and not indexable.", "Iterate, or convert to a sorted list for display."),
            ("point[0] = 7", "Tuples are immutable.", "Create a new tuple with the changed value."),
        ],
        debug=(
            'roles = {"admin", "student"}\nprint(roles[0])',
            'Traceback (most recent call last):\n  File "main.py", line 2, in <module>\n    print(roles[0])\nTypeError: \'set\' object is not subscriptable',
            "A set stores unique values without positions, so there is no index 0. Python cannot give you 'the first' item meaningfully.",
            "Iterate over the set for membership logic, or sort it when order matters: `print(sorted(roles)[0])`. For an ordered unique collection, use `list(dict.fromkeys(items))`.",
        ),
        practice=(
            "Given the skills for three lessons as tuples, compute the skills common to all lessons (intersection), "
            "the skills unique to the first lesson (difference), and print all unique skills alphabetically.",
            "python = (\"Python\", \"DSA\", \"Git\")\nsql = (\"SQL\", \"Python\", \"Git\")\nbackend = (\"Backend\", \"Python\", \"Git\")\n# compute intersection, difference, union\n",
            ["Convert tuples to sets for set operations.", "Intersection uses &.", "Union uses |."],
            "Common: Git, Python; first-only: DSA; all unique sorted alphabetically.",
        ),
        summary=[
            "Tuples are immutable ordered records.",
            "Sets hold unique, unordered values with fast membership.",
            "`{}` is a dict; `set()` creates an empty set.",
            "Set operations express union, intersection and difference directly.",
        ],
        assignment=(
            "Represent seven daily study sessions as tuples of (day, minutes). Use a set to count distinct days with at least 60 minutes, "
            "unpack each tuple in a loop, and print the distinct active days sorted."
        ),
        questions=[
            Q("mcq", "What is `len({1, 2, 2, 3, 3, 3})`?", options=["6", "5", "3", "1"], correct=2, explanation="A set stores unique values, so it contains 1, 2 and 3: length 3.", concept="sets", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\npoint = (2, 4)\nx, y = point\nprint(x + y)\n```", options=["24", "6", "(2, 4)", "Error"], correct=1, explanation="Unpacking assigns 2 to x and 4 to y, so the sum is 6.", concept="tuple unpacking", anchor=2),
            Q("find_error", "What is wrong with `s = {1, 2}; print(s[0])`?", options=["sets need sorted()", "sets are not indexable", "0 is not in the set", "braces are wrong"], correct=1, explanation="Sets are unordered, so they do not support indexing. Iterate or sort into a list.", concept="sets", anchor=4),
            Q("short_answer", "When would you choose a set over a list?", accept=["when uniqueness matters", "for fast membership checks", "to remove duplicates", "when order does not matter"], keywords=["unique", "member"], explanation="Use a set when values must be unique or when you need fast `in` checks and order is irrelevant.", concept="collection choice", anchor=5, difficulty="medium"),
            Q("true_false", "A tuple containing only hashable values can be used as a dictionary key.", options=["True", "False"], correct=0, explanation="Tuples are immutable and hashable when their contents are hashable, so they can be dictionary keys.", concept="hashability", anchor=8, difficulty="medium"),
        ],
        skills=PY,
    ),
    L(
        day=12,
        week=2,
        title="Dictionaries and a word-frequency project",
        goal="Model records with key/value pairs and build a text-frequency counter.",
        objectives=["Create and update dictionaries", "Use get, keys, values and items", "Iterate and sort dictionary data", "Build a word-frequency counter"],
        concept=(
            "A **dictionary** maps unique keys to values. Lookups are fast because keys are hashed. Dictionaries are the natural representation of "
            "records and JSON: a user, an API response, a retrieved chunk with metadata, or an LLM message all fit key/value structure."
        ),
        why=(
            "APIs speak JSON, which maps directly to Python dictionaries. RAG metadata, model responses and configuration are all dictionaries. "
            "A frequency dictionary also demonstrates a core algorithmic pattern: accumulate counts by key."
        ),
        real_world=(
            "An embedding record stores `{id, text, source, page, vector}`. An LLM response is parsed into a dict. "
            "Search systems count term frequencies before ranking. Every backend you build will be full of dicts."
        ),
        analogy=(
            "A dictionary is a contact list. A name (key) points to a phone number (value). You do not search every page; you jump directly to the name. "
            "Adding the same name twice replaces the stored number rather than creating a duplicate entry."
        ),
        mechanics=[
            "Create with `{}` or `dict(key=value)`.",
            "Read with `d[key]`; this raises KeyError if the key is absent.",
            "Read safely with `d.get(key, default)`.",
            "Add or replace with `d[key] = value`.",
            "Iterate with `.keys()`, `.values()` or `.items()`; items yields key/value pairs.",
        ],
        syntax='''student = {"name": "Ada", "xp": 120}
student["xp"] = student["xp"] + 20
print(student.get("streak", 0))
for key, value in student.items():
    print(key, value)''',
        syntax_note=(
            "Keys must be hashable (strings, numbers, tuples). Values can be anything. In Python 3.7+ insertion order is preserved, "
            "but do not confuse order with sorting — use `sorted()` for deterministic output."
        ),
        example_title="word frequency with cleaned text",
        example_code='''text = "RAG uses retrieval. Retrieval finds relevant chunks, then RAG answers."
words = text.lower().replace(".", "").replace(",", "").split()
counts = {}

for word in words:
    counts[word] = counts.get(word, 0) + 1

ranked = sorted(counts.items(), key=lambda pair: pair[1], reverse=True)
for word, count in ranked[:5]:
    print(f"{word}: {count}")''',
        line_by_line=[
            "The text is lowercased so `Retrieval` and `retrieval` count together.",
            "Punctuation is removed before splitting on whitespace.",
            "An empty dictionary will hold word → count.",
            "`counts.get(word, 0)` returns the current count or 0, then adds one and stores it back.",
            "`counts.items()` produces (word, count) tuples.",
            "`sorted` with a key function orders by count; `reverse=True` puts the largest first.",
            "Only the top five pairs are printed.",
        ],
        output="""rag: 2
retrieval: 2
uses: 1
finds: 1
relevant: 1""",
        mistakes=[
            ("counts[word] += 1", "The key does not exist on the first occurrence, so this raises KeyError.", "Initialise with `counts[word] = counts.get(word, 0) + 1`."),
            ('student["age"]', "Reading a missing key raises KeyError.", "Use `.get(\"age\")` or check `if \"age\" in student`."),
            ("for key in student:\n    print(key, student[key])", "This works, but mutating the dictionary during iteration raises RuntimeError.", "Iterate over a copy or collect changes first."),
            ("Using a list as a key", "Lists are unhashable and cannot be dictionary keys.", "Use a tuple or a string id instead."),
        ],
        debug=(
            'counts = {}\nfor word in ["rag", "rag", "agent"]:\n    counts[word] += 1',
            'Traceback (most recent call last):\n  File "main.py", line 3, in <module>\n    counts[word] += 1\nKeyError: \'rag\'',
            "The first time `rag` is seen, no value exists yet, so reading `counts['rag']` raises KeyError. Increment assumes an existing number.",
            "Seed the count safely: `counts[word] = counts.get(word, 0) + 1`. On the first pass the default 0 is used, then 1 is stored.",
        ),
        practice=(
            "Count word frequencies in a three-sentence paragraph. Ignore case and punctuation, print the top three words with counts, "
            "and print the total number of unique words.",
            'text = "AI agents use tools. Agents plan, call tools and check results."\n# build a frequency dict, rank, print\n',
            ["Normalise with lower().", "Use get(word, 0) + 1.", "Sort items by count descending."],
            "Top counts for 'agents' and 'tools', plus a unique-word total.",
        ),
        summary=[
            "Dictionaries map unique hashable keys to values.",
            "`d[key]` raises KeyError on missing keys; `get` is safe.",
            "`.items()` yields key/value pairs for iteration.",
            "Frequency counting uses `counts.get(key, 0) + 1`.",
        ],
        assignment=(
            "Build the Week 2 word-frequency project: read a paragraph, clean it, count words, exclude a stop-word set "
            "(the, a, and, of, to), print the top five, and print the unique word count. Then write a short README describing the pipeline."
        ),
        questions=[
            Q("mcq", "What does `d.get(\"missing\", 0)` return when the key is absent?", options=["KeyError", "None", "0", "An empty string"], correct=2, explanation="`get` returns the provided default instead of raising KeyError.", concept="dictionary access", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\nd = {\"a\": 1}\nd[\"a\"] = 2\nd[\"b\"] = 3\nprint(d)\n```", options=["{'a': 1, 'b': 3}", "{'a': 2, 'b': 3}", "{'a': 2}", "Error"], correct=1, explanation="Assigning an existing key replaces its value; assigning a new key adds it. A is now 2.", concept="dictionary updates", anchor=2),
            Q("find_error", "Why does `counts[word] += 1` fail on the first occurrence?", options=["+= is invalid", "the key does not exist yet", "word is a string", "counts must be a list"], correct=1, explanation="Augmented assignment still reads the missing key before writing, so it raises KeyError. Seed with get().", concept="frequency counting", anchor=4),
            Q("short_answer", "Why are dictionaries a natural fit for JSON data?", accept=["json objects are key value pairs", "both use keys and values", "json maps to dictionaries", "json objects become dicts"], keywords=["key", "value"], explanation="JSON objects are key/value maps, which map directly to Python dictionaries with string keys.", concept="dictionaries", anchor=5),
            Q("true_false", "Dictionary keys must be unique.", options=["True", "False"], correct=0, explanation="Assigning an existing key replaces its value, so a dictionary cannot hold duplicate keys.", concept="dictionary keys", anchor=8),
        ],
        skills=PY,
    ),
]
