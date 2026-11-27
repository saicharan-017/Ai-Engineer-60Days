from .schema import L, Q

SQL = ["SQL"]
DSA = ["DSA", "Python"]

DAYS = [
    L(
        day=25,
        week=5,
        title="SQL joins and relational thinking",
        goal="Combine related tables correctly with inner and left joins.",
        objectives=["Explain primary and foreign keys", "Write INNER and LEFT JOIN queries", "Aggregate across joined tables", "Avoid duplicate-row mistakes"],
        concept=(
            "Relational databases avoid duplication by splitting data into related tables. A **primary key** uniquely identifies a row; "
            "a **foreign key** points to a row in another table. A **JOIN** combines rows based on a matching condition. "
            "`INNER JOIN` keeps only matches; `LEFT JOIN` keeps every row from the left table and fills missing right-side values with NULL."
        ),
        why=(
            "Real questions span tables: which students are enrolled, which courses have no students, which documents have no embeddings. "
            "Choosing the wrong join silently drops records or duplicates totals, producing confident but wrong analytics."
        ),
        real_world=(
            "A learning platform joins users → progress → lessons. A RAG system joins documents → chunks → embeddings. "
            "Billing joins accounts → subscriptions → invoices. Joins are the backbone of application data."
        ),
        analogy=(
            "Two lists: students and enrollments. An inner join is matching each student to their enrollment slips and discarding students with no slips. "
            "A left join keeps every student, writing 'none' beside those without a slip. A careless many-to-many join can duplicate a student's name once per enrollment."
        ),
        mechanics=[
            "Identify the key that links the tables.",
            "`FROM a JOIN b ON a.id = b.a_id` keeps matching pairs.",
            "`LEFT JOIN` keeps all left rows, with NULLs when no match exists.",
            "Filter with WHERE after the join; missing rows have NULL in right-side columns.",
            "Use DISTINCT or aggregate carefully when a join produces multiple rows per entity.",
        ],
        syntax='''SELECT s.name, c.title
FROM students AS s
JOIN enrollments AS e ON e.student_id = s.id
JOIN courses AS c ON c.id = e.course_id
ORDER BY s.name, c.title;''',
        syntax_note=(
            "Alias tables to keep queries readable. Put the join condition in `ON`, not in `WHERE`, especially for LEFT JOIN — "
            "a WHERE condition on the right table can turn a left join back into an inner join."
        ),
        example_title="finding courses with no enrollments",
        example_code='''import sqlite3

connection = sqlite3.connect(":memory:")
cursor = connection.cursor()
cursor.executescript("""
CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT);
CREATE TABLE enrollments (student_id INTEGER, course_id INTEGER, score INTEGER);
INSERT INTO students VALUES (1, 'Ada'), (2, 'Ravi'), (3, 'Mina');
INSERT INTO courses VALUES (10, 'Python'), (11, 'SQL'), (12, 'RAG');
INSERT INTO enrollments VALUES (1, 10, 90), (1, 11, 84), (2, 10, 62), (3, 11, 92);
""")
cursor.execute("""
SELECT s.name, c.title, e.score
FROM students AS s
JOIN enrollments AS e ON e.student_id = s.id
JOIN courses AS c ON c.id = e.course_id
ORDER BY s.name, c.title
""")
print(cursor.fetchall())
cursor.execute("""
SELECT c.title, COUNT(e.student_id) AS enrolled
FROM courses AS c
LEFT JOIN enrollments AS e ON e.course_id = c.id
GROUP BY c.id, c.title
ORDER BY enrolled, c.title
""")
print(cursor.fetchall())
connection.close()''',
        line_by_line=[
            "Three related tables model students, courses and the enrollments between them.",
            "Enrollments is a junction table carrying student_id, course_id and the score.",
            "The first query joins students to enrollments, then to courses.",
            "Only rows with complete matches survive the two inner joins.",
            "The second query starts from courses so every course is preserved.",
            "LEFT JOIN attaches enrollments where they exist and NULLs otherwise.",
            "COUNT(e.student_id) counts non-NULL enrollments, revealing RAG has zero.",
        ],
        output="""[('Ada', 'Python', 90), ('Ada', 'SQL', 84), ('Mina', 'SQL', 92), ('Ravi', 'Python', 62)]
[('RAG', 0), ('Python', 2), ('SQL', 2)]""",
        example_note="The schema intentionally has no foreign-key constraints for brevity; production schemas should declare them and enforce integrity.",
        mistakes=[
            ("Using a comma-separated FROM without a join condition", "This creates a cartesian product: every row paired with every row.", "Use explicit JOIN ... ON syntax."),
            ("Adding `WHERE e.score > 80` to a LEFT JOIN", "Students with no enrollment have NULL and are removed, defeating the left join.", "Put the condition in ON, or accept the filtering intentionally."),
            ("Summing an amount after joining a one-to-many table", "The parent value is repeated once per child, inflating totals.", "Aggregate the child table first or use DISTINCT appropriately."),
            ("Selecting only s.name when grouping by s.id", "Some databases require all selected columns to be grouped.", "Group by all selected non-aggregated columns."),
        ],
        debug=(
            'SELECT s.name, c.title\nFROM students s\nJOIN enrollments e ON e.student_id = s.id\nJOIN courses c ON c.id = e.course_id\nWHERE e.score > 80\nORDER BY s.name;',
            "Result: Ada Python, Ada SQL, Mina SQL — Ravi is missing.",
            "This is not an error. Ravi scored 62, so the WHERE filter removes him. If the report is meant to show every student including low scores, the filter is the bug.",
            "Decide the question first. For all students with their scores, remove the filter or use a LEFT JOIN and move the condition into the ON clause. Always test with a row that should be included but does not match.",
        ),
        practice=(
            "Add an `attendance` table to the schema and write three queries: (1) every student with their enrollment count including zero, "
            "(2) courses with average score above 75, (3) students with no enrollments. Print each result.",
            "import sqlite3\nconnection = sqlite3.connect(\":memory:\")\n# create students, courses, enrollments, attendance\n",
            ["Use LEFT JOIN for zero-count rows.", "COUNT(e.student_id) ignores NULLs.", "Use HAVING for the average condition.", "Use IS NULL to find missing enrollments."],
            "Three result sets that include zero-enrollment entities where expected.",
        ),
        summary=[
            "Primary keys identify rows; foreign keys create relationships.",
            "INNER JOIN keeps matches; LEFT JOIN preserves the left side.",
            "Filter placement can change join semantics.",
            "Joining one-to-many tables can duplicate parent values.",
        ],
        assignment=(
            "Extend the Student Management System with enrollments and attendance. Produce a report of every course with enrolled count, "
            "average score and average attendance, including courses with no data. Explain each join choice in the README."
        ),
        questions=[
            Q("mcq", "Which join keeps all rows from the left table?", options=["INNER JOIN", "LEFT JOIN", "CROSS JOIN", "SELF JOIN"], correct=1, explanation="LEFT JOIN preserves every left row and fills unmatched right columns with NULL.", concept="joins", anchor=1),
            Q("predict_output", "If Ada has two enrollments and you compute `SELECT SUM(score) FROM students s JOIN enrollments e ON s.id=e.student_id WHERE s.name='Ada'`, what does it sum?", options=["Ada's average score", "Both enrollment scores", "Only the first score", "Zero"], correct=1, explanation="The join produces one row per enrollment, so SUM aggregates both scores.", concept="join duplication", anchor=2, difficulty="medium"),
            Q("find_error", "Why does a LEFT JOIN return fewer rows after adding a WHERE condition on the right table?", options=["LEFT JOIN is broken", "the WHERE condition removes NULL rows", "the join order is wrong", "SQL requires DISTINCT"], correct=1, explanation="Unmatched rows have NULL in right-side columns, so a comparison filters them out. Move the condition to ON to preserve the left side.", concept="join filtering", anchor=4, difficulty="medium"),
            Q("short_answer", "What does a foreign key represent?", accept=["a reference to a row in another table", "a link between two tables", "an id pointing to a primary key", "a relationship constraint"], keywords=["reference", "another table"], explanation="A foreign key stores a value that references a primary key in another table, expressing a relationship and enabling integrity checks.", concept="keys", anchor=5),
            Q("true_false", "A junction table is commonly used to model many-to-many relationships.", options=["True", "False"], correct=0, explanation="A junction table stores pairs of foreign keys (plus any relationship data), enabling many-to-many relationships.", concept="relationships", anchor=8),
        ],
        skills=SQL,
    ),
    L(
        day=26,
        week=5,
        title="Big-O: reasoning about scale",
        goal="Estimate time and space growth, and choose algorithms for real constraints.",
        objectives=["Explain Big-O in practical terms", "Recognise common complexity classes", "Analyse loops and nested loops", "Trade time against space"],
        concept=(
            "**Big-O notation** describes how the work done by an algorithm grows as the input size grows. It ignores machine speed and small constants, "
            "focusing on the dominant term. O(1) is constant, O(log n) halves the problem, O(n) touches each item once, O(n log n) is typical of efficient sorting, "
            "and O(n²) appears with nested loops over the same input."
        ),
        why=(
            "A solution that feels fast on 100 records can fail on a million. Interviews and production systems both require reasoning about scale. "
            "Understanding complexity helps you choose a set over a list for membership, or a hash map over a double loop."
        ),
        real_world=(
            "Vector search uses approximate nearest-neighbour indexes to avoid comparing a query to every embedding. "
            "Database indexes turn O(n) scans into O(log n) lookups. Caching turns repeated expensive work into O(1) access."
        ),
        analogy=(
            "Finding a name in an unsorted pile is O(n): check each card. Finding it in a sorted phone book is O(log n): open the middle, choose a half, repeat. "
            "Checking whether a name is on a guest list is O(1): jump straight to it. Big-O is the shape of that effort, not the seconds on your stopwatch."
        ),
        mechanics=[
            "Identify the input size and name it n.",
            "Count how many times the core operation runs as n grows.",
            "Drop constants and lower-order terms: 3n + 20 becomes O(n).",
            "Nested loops over the same input usually multiply: O(n × n) = O(n²).",
            "Space complexity counts extra memory beyond the input.",
        ],
        syntax='''import time

numbers = list(range(20000))
target = 19999

start = time.perf_counter()
found = target in numbers          # O(n) scan
list_time = time.perf_counter() - start

lookup = set(numbers)
start = time.perf_counter()
found = target in lookup           # O(1) average
set_time = time.perf_counter() - start

print("list scan:", round(list_time, 5))
print("set lookup:", round(set_time, 5))''',
        syntax_note=(
            "Timing shows real performance but varies by machine. Big-O explains the trend. Use timing to validate a hypothesis, not to prove complexity. "
            "Average-case hash operations are O(1), but worst-case collisions can degrade to O(n)."
        ),
        example_title="counting operations instead of seconds",
        example_code='''def count_pairs(items):
    operations = 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            operations += 1
    return operations

for n in [5, 10, 20]:
    print(n, count_pairs(list(range(n))))

# The number of pairs is n * (n - 1) / 2, which is O(n^2).''',
        line_by_line=[
            "The function counts how many times the inner statement runs.",
            "The outer loop chooses the first index.",
            "The inner loop starts after it, avoiding duplicate pairs.",
            "The counter increments for every pair.",
            "For each n, the count is printed.",
            "The formula confirms quadratic growth: doubling n roughly quadruples the work.",
        ],
        output="""5 10
10 45
20 190""",
        example_note="10 → 45 and 20 → 190: doubling the input is close to four times the work, the signature of O(n²).",
        mistakes=[
            ("Assuming nested loops are always O(n²)", "If the inner loop runs a constant number of times, the complexity may still be O(n).", "Count how the inner bound changes with n."),
            ("Using `x in list` inside a loop over the same list", "Each membership check is O(n), making the whole loop O(n²).", "Convert to a set once for O(1) average membership."),
            ("Optimising a single pass while keeping a nested sort", "The dominant term determines growth.", "Find the most expensive step and improve that first."),
            ("Ignoring space complexity", "A cache or duplicate structure may use too much memory.", "State both time and extra space."),
        ],
        debug=(
            'def has_duplicate(items):\n    for i in range(len(items)):\n        for j in range(i + 1, len(items)):\n            if items[i] == items[j]:\n                return True\n    return False',
            "Correct, but O(n²): with 100,000 items the worst case performs about five billion comparisons.",
            "The code is logically correct but will time out on large inputs. The nested loop compares every pair, which grows quadratically.",
            "Use a set to remember seen values: O(n) time and O(n) space. Recognising the pattern 'have I seen this before?' is the cue to reach for a hash set.",
        ),
        practice=(
            "Write two functions that count duplicate values in a list: one O(n²) and one O(n). Print counts for a list of 10 values, "
            "then explain in two sentences why the set version scales better.",
            "def slow_duplicates(items):\n    ...\n\ndef fast_duplicates(items):\n    ...\n",
            ["Nested loops compare pairs.", "A set tracks seen values.", "Count unique duplicates, not occurrences, and define that choice clearly."],
            "Both functions return the same count; the explanation identifies O(n²) versus O(n).",
        ),
        summary=[
            "Big-O describes growth, not exact time.",
            "Common classes: O(1), O(log n), O(n), O(n log n), O(n²).",
            "Drop constants and lower-order terms.",
            "Hash structures trade memory for speed.",
        ],
        assignment=(
            "Analyse three functions you have written in this course. State their time and space complexity, identify the dominant operation, "
            "and improve one from O(n²) to O(n) with a set or dictionary. Add comments explaining the change."
        ),
        questions=[
            Q("mcq", "What is the complexity of a single loop over n items?", options=["O(1)", "O(log n)", "O(n)", "O(n²)"], correct=2, explanation="The loop body runs once per item, so work grows linearly with n.", concept="complexity", anchor=1),
            Q("predict_output", "If an O(n²) algorithm takes 4 seconds for n=1,000, approximately how long for n=2,000 (same machine, no overhead)?", options=["4 seconds", "8 seconds", "16 seconds", "32 seconds"], correct=2, explanation="Doubling n quadruples n², so the time grows to roughly 16 seconds.", concept="quadratic growth", anchor=2),
            Q("find_error", "Why is checking `item in my_list` inside a loop over my_list often a performance bug?", options=["lists cannot be searched", "each membership check is O(n), producing O(n²)", "in is deprecated", "it changes the list"], correct=1, explanation="Membership scans the list each time. Inside an O(n) loop, that becomes quadratic. A set gives average O(1) membership.", concept="algorithm analysis", anchor=4, difficulty="medium"),
            Q("short_answer", "Why do we drop constants in Big-O?", accept=["they do not change the growth shape", "only the dominant term matters at scale", "constants become insignificant as n grows"], keywords=["growth", "dominant"], explanation="Big-O describes the growth trend; as n grows, constants and lower-order terms become negligible relative to the dominant term.", concept="complexity", anchor=5),
            Q("true_false", "Binary search on a sorted list is O(log n).", options=["True", "False"], correct=0, explanation="Each comparison halves the remaining range, so the number of steps grows logarithmically.", concept="search complexity", anchor=8),
        ],
        skills=DSA,
    ),
    L(
        day=27,
        week=5,
        title="Array and string patterns: two pointers",
        goal="Solve sequence problems with indexes, slices and the two-pointer technique.",
        objectives=["Traverse arrays with indexes", "Use two pointers to reduce work", "Check palindromes and reverse sequences", "Reason about in-place operations"],
        concept=(
            "Many sequence problems become simpler when you control two indexes. The **two-pointer technique** starts pointers at opposite ends "
            "(or both at the start) and moves them based on a rule. It turns some O(n²) comparisons into a single O(n) pass."
        ),
        why=(
            "Strings and arrays are the most common interview inputs. Two pointers power palindrome checks, sorted-pair sums, deduplication and "
            "sliding windows. The pattern also appears in retrieval: merging ranked result lists from semantic and keyword search."
        ),
        real_world=(
            "Hybrid search merges two ranked lists; a chatbot trims context from both ends; deduplication scans sorted ids; "
            "validating a symmetric token sequence uses the same inward movement."
        ),
        analogy=(
            "Two people walk toward each other along a corridor, checking doors. They cover the corridor in one pass instead of each walking its full length. "
            "The rule for who moves next is what makes the technique correct."
        ),
        mechanics=[
            "Set `left = 0` and `right = len(items) - 1`.",
            "Compare or process the values at both pointers.",
            "Move exactly one pointer according to a clear rule.",
            "Stop when the pointers cross.",
            "For sorted pair sums, move left up to increase the sum and right down to decrease it.",
        ],
        syntax='''def is_palindrome(text):
    left, right = 0, len(text) - 1
    while left < right:
        if text[left] != text[right]:
            return False
        left += 1
        right -= 1
    return True

print(is_palindrome("level"))''',
        syntax_note=(
            "`left, right = 0, len(text) - 1` is tuple unpacking. The loop condition `left < right` avoids comparing an element with itself. "
            "For case-insensitive checks, normalise the text first."
        ),
        example_title="two-pointer palindrome with normalisation",
        example_code='''def is_palindrome(text):
    cleaned = [char.lower() for char in text if char.isalnum()]
    left, right = 0, len(cleaned) - 1
    while left < right:
        if cleaned[left] != cleaned[right]:
            return False
        left += 1
        right -= 1
    return True

samples = ["A man, a plan, a canal: Panama", "RAG", "No lemon, no melon"]
for sample in samples:
    print(f"{sample!r}: {is_palindrome(sample)}")''',
        line_by_line=[
            "The comprehension keeps only alphanumeric characters and lowercases them.",
            "Two pointers start at the first and last cleaned characters.",
            "The loop continues while the pointers have not crossed.",
            "Mismatched characters immediately prove the text is not a palindrome.",
            "Otherwise both pointers move inward for the next comparison.",
            "The result is printed for three samples with repr to show punctuation.",
        ],
        output="""'A man, a plan, a canal: Panama': True
'RAG': False
'No lemon, no melon': True""",
        mistakes=[
            ("right = len(text)", "The last valid index is len - 1. Starting at len causes IndexError.", "Use `len(text) - 1`."),
            ("while left <= right with a swap", "The middle element can be swapped with itself; for some problems this is harmless, for others it is not.", "Use `left < right` unless the problem requires the middle."),
            ("Moving both pointers after a mismatch in sorted pair sums", "You may skip a valid pair.", "Move only the pointer whose value caused the current sum to be wrong."),
            ("Normalising inside the loop repeatedly", "It wastes work and can break index alignment.", "Normalise once before the pass."),
        ],
        debug=(
            'def reverse(items):\n    left = 0\n    right = len(items)\n    while left < right:\n        items[left], items[right] = items[right], items[left]\n        left += 1\n        right -= 1\n    return items\n\nprint(reverse([1, 2, 3]))',
            'IndexError: list index out of range',
            "right starts at 3 for a three-item list. Valid indexes are 0, 1 and 2, so items[3] is out of range on the first swap.",
            "Initialise right to `len(items) - 1`. This off-by-one pattern is extremely common; always test with a one-item list and an empty list.",
        ),
        practice=(
            "Given a sorted list of numbers and a target, return the indexes of two values that sum to the target using two pointers. "
            "Return None when no pair exists. Test with positive, negative and duplicate values.",
            "def two_sum_sorted(numbers, target):\n    left, right = 0, len(numbers) - 1\n    # move pointers based on the current sum\n",
            ["If the sum is too small, increase left.", "If too large, decrease right.", "Return a tuple of indexes.", "Stop when pointers cross."],
            "The correct index pair for each target, or None when impossible.",
        ),
        summary=[
            "Two pointers reduce some quadratic scans to linear passes.",
            "The movement rule must be justified by the data's ordering.",
            "Guard index bounds with len - 1 and precise loop conditions.",
            "Normalise input once, not inside the loop.",
        ],
        assignment=(
            "Implement three functions with tests: `is_palindrome`, `reverse_in_place`, and `two_sum_sorted`. "
            "Write edge cases for empty input, one item, duplicates and no solution. State the complexity of each."
        ),
        questions=[
            Q("mcq", "Where do the pointers start in a standard palindrome check?", options=["Both at 0", "Both at the end", "One at each end", "At the middle"], correct=2, explanation="Starting at both ends and moving inward compares mirrored characters efficiently.", concept="two pointers", anchor=1),
            Q("predict_output", "What is returned?\n\n```python\ndef check(s):\n    left, right = 0, len(s) - 1\n    while left < right:\n        if s[left] != s[right]:\n            return False\n        left += 1\n        right -= 1\n    return True\n\nprint(check(\"abca\"))\n```", options=["True", "False", "Error", "None"], correct=1, explanation="The first and last characters differ (a vs a? they match), then b vs c differ, so False is returned.", concept="two pointers", anchor=2, difficulty="medium"),
            Q("find_error", "Why does `right = len(items)` break a reverse function that accesses `items[right]`?", options=["len returns a string", "the last valid index is len - 1", "tuples cannot be reversed", "left must start at 1"], correct=1, explanation="Python indexing is zero-based, so len is one past the last valid index.", concept="indexing", anchor=4),
            Q("short_answer", "In a sorted two-sum problem, why can you safely move the left pointer when the sum is too small?", accept=["because moving left increases the sum", "the values are sorted so a larger left value increases the pair sum", "smaller values cannot produce the target"], keywords=["sorted", "increase"], explanation="With a sorted array, increasing the left index selects a larger value, which increases the sum. No pair involving the old left value can work with the current right value.", concept="two pointer proof", anchor=5, difficulty="medium"),
            Q("true_false", "The two-pointer palindrome check is O(n) time and O(1) extra space when normalisation is ignored.", options=["True", "False"], correct=0, explanation="It compares each pair once and uses only two indexes, so it is linear time and constant extra space.", concept="complexity", anchor=8),
        ],
        skills=DSA,
    ),
    L(
        day=28,
        week=5,
        title="Hash maps: trading memory for speed",
        goal="Use dictionaries and sets to replace nested loops with fast lookups.",
        objectives=["Apply the seen-values pattern", "Solve two-sum with a hash map", "Group values by a computed key", "Reason about hash map trade-offs"],
        concept=(
            "A **hash map** (Python dict) stores key → value pairs with average O(1) lookup, insertion and deletion. "
            "A **hash set** stores unique keys. The core pattern is: while scanning once, remember what you have seen so the next lookup is instant. "
            "This converts many O(n²) pair searches into O(n)."
        ),
        why=(
            "Frequency counting, deduplication, caching, grouping and permission checks all rely on hash lookups. "
            "It is the single most useful interview pattern and a daily tool in backend and AI engineering."
        ),
        real_world=(
            "Embedding caches map text hashes to vectors. Rate limiters map users to request counts. RAG de-duplicates chunk ids. "
            "FastAPI dependency caches reuse objects within one request."
        ),
        analogy=(
            "A hash map is a coat check. You hand over a coat and receive a ticket (the key). Later you present the ticket and get the coat immediately, "
            "without searching every hanger. The trade-off is that you need space for the ticket desk."
        ),
        mechanics=[
            "Create an empty dict or set.",
            "Scan the input once.",
            "Compute the key you need to find (or the grouping key).",
            "Check membership in the hash structure.",
            "Store the current value/index for future lookups.",
        ],
        syntax='''seen = {}
for index, value in enumerate(numbers):
    needed = target - value
    if needed in seen:
        print(seen[needed], index)
        break
    seen[value] = index''',
        syntax_note=(
            "Keys must be hashable: strings, numbers, tuples of hashable values. Lists cannot be keys. "
            "Dictionary iteration order is insertion order, but algorithm correctness should not rely on it unless stated."
        ),
        example_title="two-sum in one pass",
        example_code='''def two_sum(numbers, target):
    seen = {}
    for index, value in enumerate(numbers):
        needed = target - value
        if needed in seen:
            return (seen[needed], index)
        seen[value] = index
    return None

print(two_sum([2, 7, 11, 15], 9))
print(two_sum([3, 3], 6))
print(two_sum([1, 2, 3], 100))''',
        line_by_line=[
            "The dictionary will map each seen value to its index.",
            "One pass visits each number with its position.",
            "For the current value, the complement needed to reach target is computed.",
            "If that complement was seen earlier, both indexes are returned immediately.",
            "Otherwise the current value and index are remembered.",
            "If the loop completes, no pair exists, so None is returned.",
        ],
        output="""(0, 1)
(0, 1)
None""",
        example_note="The second case proves duplicates work: the first 3 is stored before the second 3 looks for complement 3.",
        mistakes=[
            ("Storing the index before checking the complement", "A value could incorrectly pair with itself.", "Check first, then store — or handle the duplicate explicitly."),
            ("Using a list as a dictionary key", "Lists are unhashable and raise TypeError.", "Convert to a tuple or use a string id."),
            ("Assuming dictionary order is sorted", "Insertion order is preserved, but it is not sorted.", "Use sorted() when order matters."),
            ("Ignoring memory cost", "A hash map of one million entries consumes significant memory.", "State the O(n) space trade-off and consider streaming if memory is tight."),
        ],
        debug=(
            'def two_sum(numbers, target):\n    seen = {}\n    for i, value in enumerate(numbers):\n        seen[value] = i\n        needed = target - value\n        if needed in seen:\n            return (seen[needed], i)\n\nprint(two_sum([3, 3], 6))',
            "(1, 1)",
            "The current index is stored before the lookup, so the value finds itself as its complement. The pair is invalid because both indexes are the same.",
            "Check for the complement before storing the current value, or require `seen[needed] != i`. The order of operations is part of the algorithm.",
        ),
        practice=(
            "Write `first_unique_char(text)` that returns the index of the first non-repeating character using a frequency dictionary, "
            "or -1 if none exists. Then write `group_by_length(words)` returning a dict of length → list of words.",
            "def first_unique_char(text):\n    counts = {}\n    ...\n\ndef group_by_length(words):\n    ...\n",
            ["Build counts in one pass.", "Scan again to find the first count of 1.", "For grouping, use setdefault or a defaultdict-style pattern."],
            "Correct indexes for 'leetcode' (0) and 'aabb' (-1), plus correctly grouped words.",
        ),
        summary=[
            "Hash maps provide average O(1) lookups at O(n) memory cost.",
            "The seen-values pattern removes nested loops.",
            "Check before storing to avoid self-pairing.",
            "Hashing requires immutable, hashable keys.",
        ],
        assignment=(
            "Build a log analyser: given a list of request records, compute requests per user, the most common endpoint, "
            "the first user to repeat an endpoint, and users exceeding a rate threshold. Use dictionaries and sets, then state the complexity."
        ),
        questions=[
            Q("mcq", "What is the average time complexity of a dictionary lookup?", options=["O(1)", "O(log n)", "O(n)", "O(n²)"], correct=0, explanation="Hashing computes a bucket directly, giving average constant-time lookup.", concept="hash maps", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\ncounts = {}\nfor ch in \"aab\":\n    counts[ch] = counts.get(ch, 0) + 1\nprint(counts)\n```", options=["{'a': 1, 'b': 1}", "{'a': 2, 'b': 1}", "{'a': 2}", "Error"], correct=1, explanation="a appears twice, b once, so the frequency map is a:2, b:1.", concept="frequency maps", anchor=2),
            Q("find_error", "Why does this two-sum return the same index twice?\n\n```python\nseen[value] = i\nif target - value in seen:\n    return seen[target - value], i\n```", options=["the target is wrong", "the current value is stored before checking", "dictionaries cannot store indexes", "enumerate is missing"], correct=1, explanation="The current value is already in the map, so it can pair with itself. Check before storing or exclude the current index.", concept="algorithm order", anchor=4, difficulty="medium"),
            Q("short_answer", "What is the time-space trade-off of using a hash map?", accept=["faster lookups use extra memory", "o(n) space for o(1) lookups", "memory is traded for speed"], keywords=["memory", "speed"], explanation="A hash map stores extra keys/values to gain average constant-time lookups, increasing space usage to O(n).", concept="trade-offs", anchor=5),
            Q("true_false", "A set can be used to detect duplicates in one pass.", options=["True", "False"], correct=0, explanation="Add each item to a set; if it is already present, a duplicate exists. Average O(n) time.", concept="sets", anchor=8),
        ],
        skills=DSA,
    ),
    L(
        day=29,
        week=5,
        title="Searching and sorting",
        goal="Implement linear and binary search and use Python's sorting with custom keys.",
        objectives=["Implement linear and binary search", "Explain binary search preconditions", "Sort with key functions", "Compare sorting strategies"],
        concept=(
            "**Searching** finds an item; **sorting** arranges items by an order. Linear search checks each item in O(n). "
            "Binary search repeatedly halves a **sorted** range in O(log n). Python's `sorted` uses an efficient O(n log n) algorithm and supports a `key` function "
            "to sort records by a field without changing the records."
        ),
        why=(
            "Search is everywhere: autocomplete, vector nearest-neighbour scans, log lookup, permission checks. "
            "Sorting produces deterministic output and enables binary search, ranking and top-k reports. Interview questions frequently combine both."
        ),
        real_world=(
            "A retrieval system ranks chunks by score. A leaderboard sorts by XP. A database index is a sorted structure enabling fast lookup. "
            "Top-k selection avoids sorting the entire dataset when only a few results are needed."
        ),
        analogy=(
            "Linear search is checking every locker in a row. Binary search is using a sorted phone book: open the middle, decide which half, repeat. "
            "Sorting is arranging the lockers by number first so the fast method becomes possible."
        ),
        mechanics=[
            "Linear search: iterate and compare until found or exhausted.",
            "Binary search: maintain low and high bounds, compute mid, compare, discard half.",
            "Update bounds by ±1 to avoid an infinite loop.",
            "`sorted(items, key=...)` builds a new list; `list.sort(key=...)` mutates.",
            "Sorting is stable: equal keys keep their original relative order.",
        ],
        syntax='''def binary_search(items, target):
    low, high = 0, len(items) - 1
    while low <= high:
        mid = (low + high) // 2
        if items[mid] == target:
            return mid
        if items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1

print(binary_search([1, 3, 5, 7, 9], 7))''',
        syntax_note=(
            "Binary search requires sorted data. `(low + high) // 2` can overflow in some languages, but Python integers are unbounded. "
            "Return the index for a found item and -1 for absence, or use a clear sentinel documented in the function."
        ),
        example_title="ranking submissions with a sort key",
        example_code='''def binary_search(items, target):
    low, high = 0, len(items) - 1
    while low <= high:
        mid = (low + high) // 2
        if items[mid] == target:
            return mid
        if items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1

submissions = [
    {"student": "Ada", "score": 88, "time": 120},
    {"student": "Ravi", "score": 92, "time": 150},
    {"student": "Mina", "score": 88, "time": 90},
]
print(binary_search([10, 20, 30, 40], 30))
print(binary_search([10, 20, 30, 40], 25))
ranked = sorted(submissions, key=lambda item: (-item["score"], item["time"]))
print([(item["student"], item["score"]) for item in ranked])''',
        line_by_line=[
            "The search keeps an inclusive low/high range.",
            "The midpoint is integer division.",
            "An exact match returns the index.",
            "A smaller midpoint means the target is to the right, so low advances past mid.",
            "Otherwise the target is to the left, so high retreats before mid.",
            "The sort key creates a tuple: negative score for descending, time ascending as a tie-breaker.",
            "The formatted list shows the final ranking.",
        ],
        output="""2
-1
[('Ravi', 92), ('Mina', 88), ('Ada', 88)]""",
        example_note="Negative numbers invert the order for the first key while keeping the second ascending. A tuple key is the cleanest way to express multi-field ranking.",
        mistakes=[
            ("Running binary search on an unsorted list", "The halving logic is invalid without order, so results are unpredictable.", "Sort first or use a linear search."),
            ("low = mid instead of mid + 1", "The range may stop shrinking, causing an infinite loop.", "Move past the examined midpoint."),
            ("Sorting and assigning the return of list.sort()", "sort() returns None.", "Use sorted() if you need the return value."),
            ("Sorting by the whole dictionary", "Dictionaries are not orderable, so Python raises TypeError.", "Provide a key function that extracts a comparable field."),
        ],
        debug=(
            'def binary_search(items, target):\n    low, high = 0, len(items) - 1\n    while low < high:\n        mid = (low + high) // 2\n        if items[mid] == target:\n            return mid\n        if items[mid] < target:\n            low = mid\n        else:\n            high = mid\n    return -1\n\nprint(binary_search([1, 3, 5], 5))',
            "The loop never terminates (or returns -1 without checking the final element).",
            "Using `low < high` with `low = mid` and `high = mid` can leave the range unchanged, and it also skips the case where low equals high. The final element is never checked.",
            "Use `while low <= high` with `low = mid + 1` and `high = mid - 1`. Trace a two-item list on paper: that is where most binary-search bugs hide.",
        ),
        practice=(
            "Implement `linear_search` and `binary_search`. Then take a list of submission dictionaries and produce a top-3 ranking by score descending, "
            "time ascending. Print the index of a known target and the ranking.",
            "def linear_search(items, target):\n    ...\n\ndef binary_search(items, target):\n    ...\n\nsubmissions = [...]\n",
            ["Use enumerate for linear search.", "Binary search needs a sorted numeric list.", "Use a tuple key for multi-field sorting.", "Slice the top three."],
            "Correct indexes for found and missing targets, and a deterministically ranked top three.",
        ),
        summary=[
            "Binary search is O(log n) but requires sorted data.",
            "Boundary updates must shrink the range.",
            "Python sorting is stable and O(n log n).",
            "`key` functions express ranking rules safely.",
        ],
        assignment=(
            "Build a leaderboard for the Coding Arena: sort submissions by passed tests descending, runtime ascending and submission time ascending. "
            "Return the top 10 and explain each tie-break. Add tests for empty and single-entry input."
        ),
        questions=[
            Q("mcq", "What is the time complexity of binary search?", options=["O(1)", "O(log n)", "O(n)", "O(n log n)"], correct=1, explanation="Each comparison halves the remaining range, giving logarithmic steps.", concept="binary search", anchor=1),
            Q("predict_output", "What is the result of `binary_search([1, 3, 5, 7], 4)`?", options=["1", "2", "-1", "None"], correct=2, explanation="4 is not present, so the search exhausts the range and returns the documented -1.", concept="binary search", anchor=2),
            Q("find_error", "Why can binary search return wrong results on an unsorted list?", options=["the list is too short", "halving assumes sorted order", "Python cannot compare ints", "the midpoint formula is wrong"], correct=1, explanation="The decision to discard a half is only valid if values are ordered. Otherwise the target may be in the discarded half.", concept="preconditions", anchor=4),
            Q("short_answer", "What is a stable sort?", accept=["equal elements keep their original order", "items with equal keys preserve input order", "stability preserves relative order"], keywords=["equal", "order"], explanation="A stable sort preserves the relative order of elements whose keys compare equal.", concept="sorting", anchor=5, difficulty="medium"),
            Q("true_false", "`list.sort()` returns the sorted list.", options=["True", "False"], correct=1, explanation="It sorts in place and returns None. Use `sorted()` for a new list.", concept="sorting", anchor=8),
        ],
        skills=DSA,
    ),
    L(
        day=30,
        week=5,
        title="Recursion and DSA review",
        goal="Write recursive functions with a base case and choose recursion or iteration deliberately.",
        objectives=["Identify a base case and recursive step", "Trace the call stack", "Use memoisation for repeated work", "Compare recursion with iteration"],
        concept=(
            "**Recursion** solves a problem by calling the same function on a smaller version of the problem. Every recursive function needs a **base case** "
            "that stops the calls, and a **recursive step** that moves toward it. Each call uses stack memory, so depth matters."
        ),
        why=(
            "Trees, nested JSON, directory structures, parsers and divide-and-conquer algorithms are naturally recursive. "
            "Interviewers use recursion to test whether you can define a problem precisely and reason about termination."
        ),
        real_world=(
            "A directory walk visits nested folders; a JSON serializer traverses nested objects; a decision tree evaluates nodes; "
            "merge sort divides a list into halves. Recursive descent parsers process nested expressions."
        ),
        analogy=(
            "Russian nesting dolls. To count all dolls, open one and apply the same counting process to the smaller doll inside. "
            "The tiniest doll has no inner doll — that is the base case. Without it, you would keep opening forever."
        ),
        mechanics=[
            "Define the base case for the smallest input.",
            "Define the recursive step using a smaller input.",
            "Confirm every call moves toward the base case.",
            "Trace how values are returned back up the call stack.",
            "Memoise repeated subproblems to avoid exponential work.",
        ],
        syntax='''def factorial(n):
    if n <= 1:          # base case
        return 1
    return n * factorial(n - 1)

print(factorial(5))''',
        syntax_note=(
            "The base case must be reachable and correct. Recursion depth is limited (Python's default is around 1,000 calls). "
            "For linear repetition, a loop is usually simpler and cheaper; use recursion when the data is genuinely nested or divide-and-conquer."
        ),
        example_title="Fibonacci with and without memoisation",
        example_code='''def fib_slow(n):
    if n <= 1:
        return n
    return fib_slow(n - 1) + fib_slow(n - 2)

def fib_fast(n, memo=None):
    memo = {} if memo is None else memo
    if n <= 1:
        return n
    if n not in memo:
        memo[n] = fib_fast(n - 1, memo) + fib_fast(n - 2, memo)
    return memo[n]

print("slow:", [fib_slow(n) for n in range(8)])
print("fast:", [fib_fast(n) for n in range(8)])
print("depth check:", fib_fast(40))''',
        line_by_line=[
            "The slow version uses the definition directly, recomputing the same values many times.",
            "The base case returns n for 0 or 1.",
            "The fast version accepts a memo dictionary, usually optional at the call site.",
            "A fresh memo is created only when none is supplied.",
            "The base case is identical; without it the recursion would never stop.",
            "Computed values are stored before returning, so repeated subproblems are O(1) lookups.",
            "Both sequences are correct, but the fast version handles much larger n.",
        ],
        output="""slow: [0, 1, 1, 2, 3, 5, 8, 13]
fast: [0, 1, 1, 2, 3, 5, 8, 13]
depth check: 102334155""",
        example_note="Do not use fib_slow(40): it performs an exponential number of calls. The memoised version is linear.",
        mistakes=[
            ("Missing base case", "The function calls itself forever until RecursionError or a timeout.", "Write the smallest input's answer first and verify it returns immediately."),
            ("Calling with the same input", "The recursion never shrinks the problem.", "Ensure the argument moves toward the base case."),
            ("Mutable default memo={}", "The cache persists across independent calls and contaminates results.", "Use `memo=None` and create a dict inside."),
            ("Using deep recursion for a simple loop", "It risks RecursionError and uses extra stack memory.", "Use iteration for linear repetition."),
        ],
        debug=(
            'def countdown(n):\n    print(n)\n    countdown(n - 1)\n\ncountdown(3)',
            "3\n2\n1\n0\n-1\n...\nRecursionError: maximum recursion depth exceeded",
            "The function prints and recurses but never stops. There is no base case, so it continues below zero until Python's stack limit.",
            "Add `if n < 0: return` before the print, or use `if n == 0: return` depending on whether zero should print. Every recursive function needs an exit condition.",
        ),
        practice=(
            "Implement recursive `sum_list(items)`, `count_down(n)`, and `fib(n)` with memoisation. Then rewrite sum_list iteratively. "
            "Add tests for empty input, one item and an n that would be too slow without memoisation.",
            "def sum_list(items):\n    ...\n\ndef fib(n, memo=None):\n    ...\n",
            ["Base case for the empty list returns 0.", "Recursive step adds the first item to the sum of the rest.", "For fib, store results in a memo dictionary."],
            "Correct sums, countdown output, and fib(50) returning quickly (12586269025).",
        ),
        summary=[
            "Recursion needs a base case and progress toward it.",
            "Each call consumes stack space.",
            "Memoisation removes repeated subproblem work.",
            "Prefer iteration for simple linear repetition.",
        ],
        assignment=(
            "Week 5 review: implement a recursive directory-like tree walker over nested dictionaries representing modules and lessons. "
            "Count lessons, find the maximum depth, and print paths. Then implement the same aggregation with an explicit stack. Compare readability and complexity."
        ),
        questions=[
            Q("mcq", "What happens if a recursive function has no base case?", options=["It returns None", "It runs until RecursionError or timeout", "Python optimises it automatically", "It becomes iterative"], correct=1, explanation="Without a stopping condition, calls continue until the stack or time limit is exhausted.", concept="recursion", anchor=1),
            Q("predict_output", "What is printed?\n\n```python\ndef f(n):\n    if n == 0:\n        return 0\n    return n + f(n - 1)\n\nprint(f(4))\n```", options=["4", "10", "24", "0"], correct=1, explanation="The sum is 4 + 3 + 2 + 1 + 0 = 10, returned back up the stack.", concept="recursion trace", anchor=2),
            Q("find_error", "Why does `fib(35)` become extremely slow without memoisation?", options=["Python has no math", "the same subproblems are recomputed exponentially", "recursion is always slow", "the base case is wrong"], correct=1, explanation="Naive Fibonacci recomputes overlapping subproblems many times, giving exponential growth. Memoisation stores each result once.", concept="memoisation", anchor=4, difficulty="medium"),
            Q("short_answer", "What two parts must every recursive function have?", accept=["a base case and a recursive step", "base case and progress toward it", "termination condition and recursive call"], keywords=["base case", "recursive"], explanation="A base case stops the recursion, and a recursive step makes progress toward that base case.", concept="recursion", anchor=5),
            Q("true_false", "Deep recursion uses more stack memory than an equivalent loop.", options=["True", "False"], correct=0, explanation="Each recursive call adds a stack frame, while a loop reuses one frame.", concept="call stack", anchor=8),
        ],
        skills=DSA,
    ),
]
