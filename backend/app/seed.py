"""Idempotent database seeding for curriculum, practice, projects and demo data.

Run with: python -m app.seed
"""
from __future__ import annotations

import random
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select

from .content import CURRICULUM, CURRICULUM_BY_DAY, WEEKS
from .database import SessionLocal, init_db
from .models import (
    Achievement,
    Assessment,
    AssessmentQuestion,
    CodingProblem,
    CodingSubmission,
    Course,
    LearningActivity,
    LearningProgress,
    Lesson,
    LessonQuestion,
    LessonSection,
    Module,
    Project,
    ProjectProgress,
    QuestionAttempt,
    QuizAttempt,
    SkillMastery,
    User,
    UserProfile,
    utcnow,
)
from .security import hash_password
from .services.gamification import evaluate_achievements
from .services.progress import canonical_skill, refresh_streak, update_mastery


def _course(db) -> Course | None:
    return db.execute(select(Course).where(Course.slug == "ai-engineer-60")).scalar_one_or_none()


def seed_curriculum(db) -> Course:
    existing = _course(db)
    if existing:
        return existing
    course = Course(
        slug="ai-engineer-60",
        title="AI ENGINEER 60",
        description=(
            "A 45-day guided transformation from Python beginner to entry-level AI engineer. "
            "Two focused hours per day, Sundays off, ending with an enterprise document-intelligence capstone."
        ),
        start_date=date(2026, 12, 10),
        end_date=date(2027, 1, 30),
        total_days=45,
        planned_hours=90,
    )
    db.add(course)
    db.flush()

    modules: dict[int, Module] = {}
    for week in WEEKS:
        module = Module(
            course_id=course.id,
            week_number=week["week"],
            title=week["title"],
            summary=week["summary"],
            objectives=week["objectives"],
            order_index=week["week"],
        )
        db.add(module)
        modules[week["week"]] = module
    db.flush()

    for day in CURRICULUM:
        lesson = Lesson(
            module_id=modules[day["week"]].id,
            day_number=day["day"],
            study_date=date.fromisoformat(day["date"]),
            title=day["title"],
            summary=day["week_summary"],
            goal=day["goal"],
            objectives=day["objectives"],
            skills=day["skills"],
            estimated_minutes=day["estimated_minutes"],
        )
        db.add(lesson)
        db.flush()
        for section in day["sections"]:
            db.add(
                LessonSection(
                    lesson_id=lesson.id,
                    kind=section["kind"],
                    title=section["title"],
                    body=section["body"],
                    code=section.get("code"),
                    output=section.get("output"),
                    language=section.get("language", "python"),
                    order_index=section["order_index"],
                    est_minutes=section["est_minutes"],
                )
            )
        for index, question in enumerate(day["questions"]):
            skill = question["skill"]
            if skill == "Python" and day["day"] > 18 and day["skills"]:
                skill = day["skills"][0]
            db.add(
                LessonQuestion(
                    lesson_id=lesson.id,
                    kind=question["kind"],
                    prompt=question["prompt"],
                    options=question["options"],
                    answer=question["answer"],
                    explanation=question["explanation"],
                    misconception=question["misconception"],
                    concept=question["concept"],
                    skill=canonical_skill(skill),
                    difficulty=question["difficulty"],
                    anchor_order=question["anchor_order"],
                    order_index=index,
                )
            )
    db.commit()
    return course


def P(
    slug,
    title,
    category,
    difficulty,
    statement,
    *,
    examples,
    starter,
    solution,
    explanation,
    hints,
    tests,
    skill="Python",
    week=1,
    xp=15,
    is_daily=False,
    input_format="",
    output_format="",
    constraints="",
):
    return {
        "slug": slug,
        "title": title,
        "category": category,
        "difficulty": difficulty,
        "statement": statement,
        "input_format": input_format,
        "output_format": output_format,
        "constraints": constraints,
        "examples": examples,
        "starter_code": starter,
        "solution_code": solution,
        "solution_explanation": explanation,
        "hints": hints,
        "test_cases": [{"input": case[0], "expected": case[1], "hidden": True} for case in tests],
        "mode": "function",
        "function_name": "solve",
        "skill": skill,
        "week_number": week,
        "xp_reward": xp,
        "is_practice": True,
        "is_daily": is_daily,
        "is_published": True,
    }


PROBLEMS = [
    P("sum-two-numbers", "Sum two numbers", "Python fundamentals", "beginner",
      "Write a function that returns the sum of two numbers.",
      examples=[{"input": "2 3", "output": "5", "explanation": "2 + 3 = 5"}],
      starter="def solve(a, b):\n    # Return the sum of a and b\n    ...\n",
      solution="def solve(a, b):\n    return a + b\n",
      explanation="Addition is the whole task; no printing is needed because the test harness reads the return value.",
      hints=["Use the + operator.", "Do not print inside solve; return the value."],
      tests=[([2, 3], 5), ([-1, 1], 0), ([100, 250], 350)], is_daily=True),
    P("even-or-odd", "Even or odd", "Python fundamentals", "beginner",
      "Return the string 'even' if n is even, otherwise 'odd'. Zero is even.",
      examples=[{"input": "4", "output": "even", "explanation": "4 % 2 == 0"}],
      starter="def solve(n):\n    ...\n",
      solution="def solve(n):\n    return 'even' if n % 2 == 0 else 'odd'\n",
      explanation="The remainder operator reveals parity because even numbers divide by two exactly.",
      hints=["Use n % 2.", "A conditional expression keeps this to one line."],
      tests=[([2], "even"), ([7], "odd"), ([0], "even")]),
    P("celsius-to-fahrenheit", "Celsius to Fahrenheit", "Python fundamentals", "beginner",
      "Convert a Celsius temperature to Fahrenheit using F = C * 9 / 5 + 32.",
      examples=[{"input": "0", "output": "32.0", "explanation": "0 * 9/5 + 32 = 32"}],
      starter="def solve(celsius):\n    ...\n",
      solution="def solve(celsius):\n    return celsius * 9 / 5 + 32\n",
      explanation="Multiply before dividing to preserve precision, then add the offset.",
      hints=["Use 9 / 5, not integer division.", "Return a float."],
      tests=[([0], 32.0), ([100], 212.0), ([-40], -40.0)]),
    P("reverse-string", "Reverse a string", "Python fundamentals", "beginner",
      "Return the characters of s in reverse order.",
      examples=[{"input": "hello", "output": "olleh", "explanation": "Reversing hello gives olleh"}],
      starter="def solve(s):\n    ...\n",
      solution="def solve(s):\n    return s[::-1]\n",
      explanation="A slice with step -1 walks the string backwards without a loop.",
      hints=["Slicing syntax is s[start:stop:step].", "Use a negative step."],
      tests=[(["hello"], "olleh"), ([""], ""), (["AI Engineer"], "reenignE IA")]),
    P("count-vowels", "Count vowels", "Python fundamentals", "beginner",
      "Count the vowels a, e, i, o and u in s, ignoring case.",
      examples=[{"input": "hello", "output": "2", "explanation": "e and o are vowels"}],
      starter="def solve(s):\n    ...\n",
      solution="def solve(s):\n    return sum(1 for char in s.lower() if char in 'aeiou')\n",
      explanation="Lowercasing normalises case and a generator counts matching characters.",
      hints=["Lowercase the text first.", "Test membership in a string of vowels."],
      tests=[(["hello"], 2), (["AEIOU"], 5), (["xyz"], 0)]),
    P("is-palindrome", "Palindrome check", "Python fundamentals", "beginner",
      "Return True if s reads the same forwards and backwards after removing non-alphanumeric characters and ignoring case.",
      examples=[{"input": "A man, a plan, a canal: Panama", "output": "True", "explanation": "The cleaned text is a palindrome"}],
      starter="def solve(s):\n    ...\n",
      solution="def solve(s):\n    cleaned = ''.join(c for c in s.lower() if c.isalnum())\n    return cleaned == cleaned[::-1]\n",
      explanation="Clean the text, then compare it with its reverse.",
      hints=["Use c.isalnum() to filter.", "Compare the cleaned string with its reverse."],
      tests=[(["A man, a plan, a canal: Panama"], True), (["race a car"], False), ([""], True)]),
    P("max-of-list", "Maximum value", "Python fundamentals", "beginner",
      "Return the largest number in a non-empty list without using max().",
      examples=[{"input": "[3, 9, 2]", "output": "9", "explanation": "9 is the largest value"}],
      starter="def solve(numbers):\n    ...\n",
      solution="def solve(numbers):\n    best = numbers[0]\n    for number in numbers[1:]:\n        if number > best:\n            best = number\n    return best\n",
      explanation="Start with the first value and replace the best whenever a larger value appears.",
      hints=["Initialise best with numbers[0].", "Loop over the remaining values."],
      tests=[([[3, 9, 2]], 9), ([[-5, -2, -9]], -2), ([[7]], 7)]),
    P("sum-list", "Sum a list", "Python fundamentals", "beginner",
      "Return the total of all numbers in the list.",
      examples=[{"input": "[1, 2, 3]", "output": "6", "explanation": "1 + 2 + 3 = 6"}],
      starter="def solve(numbers):\n    ...\n",
      solution="def solve(numbers):\n    return sum(numbers)\n",
      explanation="The built-in sum handles an empty list correctly and is implemented efficiently.",
      hints=["Python has a built-in sum.", "An empty list should return 0."],
      tests=[([[1, 2, 3]], 6), ([[0]], 0), ([[-2, 5, -1]], 2)]),
    P("fizzbuzz", "FizzBuzz", "Python fundamentals", "beginner",
      "Return a list for 1..n where multiples of 3 are 'Fizz', multiples of 5 are 'Buzz', multiples of both are 'FizzBuzz', and other numbers stay as strings.",
      examples=[{"input": "5", "output": "['1', '2', 'Fizz', '4', 'Buzz']", "explanation": "3 becomes Fizz and 5 becomes Buzz"}],
      starter="def solve(n):\n    result = []\n    ...\n    return result\n",
      solution="def solve(n):\n    result = []\n    for number in range(1, n + 1):\n        if number % 15 == 0:\n            result.append('FizzBuzz')\n        elif number % 3 == 0:\n            result.append('Fizz')\n        elif number % 5 == 0:\n            result.append('Buzz')\n        else:\n            result.append(str(number))\n    return result\n",
      explanation="Check divisibility by 15 first, otherwise the 3 and 5 branches would shadow it.",
      hints=["Check the combined case first.", "range(1, n + 1) includes n."],
      tests=[([5], ['1', '2', 'Fizz', '4', 'Buzz']), ([15], ['1', '2', 'Fizz', '4', 'Buzz', 'Fizz', '7', '8', 'Fizz', 'Buzz', '11', 'Fizz', '13', '14', 'FizzBuzz'])]),
    P("word-frequency", "Word frequency", "Python fundamentals", "intermediate",
      "Return a dictionary mapping each lowercase word to its count. Split on whitespace.",
      examples=[{"input": "the cat the dog", "output": "{'the': 2, 'cat': 1, 'dog': 1}", "explanation": "the appears twice"}],
      starter="def solve(text):\n    ...\n",
      solution="def solve(text):\n    counts = {}\n    for word in text.lower().split():\n        counts[word] = counts.get(word, 0) + 1\n    return counts\n",
      explanation="dict.get supplies a default so the first occurrence starts at zero; adding one counts every occurrence.",
      hints=["Lowercase before splitting.", "Use counts.get(word, 0) + 1."],
      tests=[(["the cat the dog"], {"the": 2, "cat": 1, "dog": 1}), ([""], {}), (["One one ONE"], {"one": 3})]),
    P("two-sum", "Two sum", "DSA", "intermediate",
      "Return the indices of the two numbers that add up to target. Exactly one answer exists; return indices in ascending order.",
      examples=[{"input": "[2, 7, 11, 15], 9", "output": "[0, 1]", "explanation": "2 + 7 = 9"}],
      starter="def solve(numbers, target):\n    ...\n",
      solution="def solve(numbers, target):\n    seen = {}\n    for index, number in enumerate(numbers):\n        need = target - number\n        if need in seen:\n            return [seen[need], index]\n        seen[number] = index\n    return []\n",
      explanation="A hash map remembers each value's index, turning the search for the complement into an O(1) lookup.",
      hints=["For each number, compute target - number.", "Store seen values in a dictionary."],
      tests=[([[2, 7, 11, 15], 9], [0, 1]), ([[3, 2, 4], 6], [1, 2]), ([[3, 3], 6], [0, 1])]),
    P("is-anagram", "Anagram check", "DSA", "intermediate",
      "Return True if a and b contain the same letters with the same counts, ignoring case and spaces.",
      examples=[{"input": "Listen, Silent", "output": "True", "explanation": "Both contain e,i,l,n,s,t"}],
      starter="def solve(a, b):\n    ...\n",
      solution="def solve(a, b):\n    clean = lambda value: sorted(value.lower().replace(' ', ''))\n    return clean(a) == clean(b)\n",
      explanation="Sorting the cleaned characters gives a canonical form; equal forms mean an anagram.",
      hints=["Remove spaces and lowercase both strings.", "Compare sorted character lists."],
      tests=[(["Listen", "Silent"], True), (["hello", "world"], False), (["Dormitory", "dirty room"], True)]),
    P("binary-search", "Binary search", "DSA", "intermediate",
      "Return the index of target in a sorted list, or -1 if absent.",
      examples=[{"input": "[-1, 0, 3, 5, 9, 12], 9", "output": "4", "explanation": "9 is at index 4"}],
      starter="def solve(numbers, target):\n    low, high = 0, len(numbers) - 1\n    ...\n",
      solution="def solve(numbers, target):\n    low, high = 0, len(numbers) - 1\n    while low <= high:\n        middle = (low + high) // 2\n        if numbers[middle] == target:\n            return middle\n        if numbers[middle] < target:\n            low = middle + 1\n        else:\n            high = middle - 1\n    return -1\n",
      explanation="Each comparison halves the search space, giving O(log n) time on sorted input.",
      hints=["Update low to middle + 1 when the target is larger.", "The loop condition must be low <= high."],
      tests=[([[-1, 0, 3, 5, 9, 12], 9], 4), ([[-1, 0, 3, 5, 9, 12], 2], -1), ([[5], 5], 0)]),
    P("first-unique-char", "First unique character", "DSA", "intermediate",
      "Return the index of the first character that appears exactly once, or -1 if none.",
      examples=[{"input": "leetcode", "output": "0", "explanation": "l appears once and comes first"}],
      starter="def solve(s):\n    ...\n",
      solution="def solve(s):\n    counts = {}\n    for char in s:\n        counts[char] = counts.get(char, 0) + 1\n    for index, char in enumerate(s):\n        if counts[char] == 1:\n            return index\n    return -1\n",
      explanation="Two passes: count every character, then scan in order for the first count of one.",
      hints=["Build a frequency dictionary first.", "Then enumerate the string to preserve order."],
      tests=[(["leetcode"], 0), (["loveleetcode"], 2), (["aabb"], -1)]),
    P("merge-sorted-lists", "Merge sorted lists", "DSA", "intermediate",
      "Return a single sorted list containing all values from two sorted lists.",
      examples=[{"input": "[1, 3], [2, 4]", "output": "[1, 2, 3, 4]", "explanation": "Interleave by comparing the next values"}],
      starter="def solve(a, b):\n    ...\n",
      solution="def solve(a, b):\n    merged = []\n    i = j = 0\n    while i < len(a) and j < len(b):\n        if a[i] <= b[j]:\n            merged.append(a[i]); i += 1\n        else:\n            merged.append(b[j]); j += 1\n    return merged + a[i:] + b[j:]\n",
      explanation="The two-pointer merge is the core step of merge sort and runs in linear time.",
      hints=["Advance the pointer whose value you append.", "Append the leftover tail at the end."],
      tests=[([[1, 3], [2, 4]], [1, 2, 3, 4]), ([[], [1, 2]], [1, 2]), ([[1, 2], []], [1, 2])]),
    P("valid-parentheses", "Valid parentheses", "DSA", "intermediate",
      "Return True if every bracket is closed in the correct order. The string contains only ()[]{}.",
      examples=[{"input": "()[]{}", "output": "True", "explanation": "Each opener closes correctly"}],
      starter="def solve(s):\n    ...\n",
      solution="def solve(s):\n    pairs = {')': '(', ']': '[', '}': '{'}\n    stack = []\n    for char in s:\n        if char in pairs.values():\n            stack.append(char)\n        elif not stack or stack.pop() != pairs[char]:\n            return False\n    return not stack\n",
      explanation="A stack matches the most recent unclosed opener, which is exactly LIFO nesting.",
      hints=["Push opening brackets.", "On a closing bracket, the top of the stack must match."],
      tests=[(["()[]{}"], True), (["(]"], False), (["([)]"], False), (["("], False)]),
    P("flatten-nested", "Flatten nested lists", "DSA", "intermediate",
      "Return a flat list preserving order from arbitrarily nested lists.",
      examples=[{"input": "[[1, [2, 3]], 4]", "output": "[1, 2, 3, 4]", "explanation": "All nesting is removed"}],
      starter="def solve(items):\n    ...\n",
      solution="def solve(items):\n    flat = []\n    for item in items:\n        if isinstance(item, list):\n            flat.extend(solve(item))\n        else:\n            flat.append(item)\n    return flat\n",
      explanation="Structural recursion flattens one level and delegates the rest to the same function.",
      hints=["Check isinstance(item, list).", "Extend with the recursive result."],
      tests=[([[1, [2, 3]], 4], [1, 2, 3, 4]), ([[], [1]], [1]), ([[1, 2, 3]], [1, 2, 3])]),
    P("count-pairs", "Count pairs with a target sum", "DSA", "advanced",
      "Count index pairs i < j where numbers[i] + numbers[j] equals target.",
      examples=[{"input": "[1, 2, 3, 4], 5", "output": "2", "explanation": "1+4 and 2+3"}],
      starter="def solve(numbers, target):\n    ...\n",
      solution="def solve(numbers, target):\n    seen = {}\n    count = 0\n    for number in numbers:\n        count += seen.get(target - number, 0)\n        seen[number] = seen.get(number, 0) + 1\n    return count\n",
      explanation="Each new number pairs with every earlier complement, counted in one pass.",
      hints=["Process left to right so i < j is automatic.", "Add the count of earlier complements."],
      tests=[([[1, 2, 3, 4], 5], 2), ([[1, 1, 1], 2], 3), ([[1], 2], 0)]),
    P("longest-common-prefix", "Longest common prefix", "DSA", "intermediate",
      "Return the longest common prefix of a list of strings, or an empty string if none exists.",
      examples=[{"input": "['flower', 'flow', 'flight']", "output": "fl", "explanation": "All start with fl"}],
      starter="def solve(words):\n    ...\n",
      solution="def solve(words):\n    if not words:\n        return ''\n    prefix = words[0]\n    for word in words[1:]:\n        while not word.startswith(prefix):\n            prefix = prefix[:-1]\n            if not prefix:\n                return ''\n    return prefix\n",
      explanation="Shrink the candidate prefix until every word starts with it.",
      hints=["Use the first word as the candidate.", "Shorten until startswith succeeds."],
      tests=[([["flower", "flow", "flight"]], "fl"), ([["dog", "racecar", "car"]], ""), ([["same", "same"]], "same")]),
    P("move-zeroes", "Move zeroes", "DSA", "intermediate",
      "Return a list where all zeroes are moved to the end while non-zero values keep their order.",
      examples=[{"input": "[0, 1, 0, 3, 12]", "output": "[1, 3, 12, 0, 0]", "explanation": "Non-zero order is preserved"}],
      starter="def solve(numbers):\n    ...\n",
      solution="def solve(numbers):\n    result = [n for n in numbers if n != 0]\n    return result + [0] * (len(numbers) - len(result))\n",
      explanation="Collect non-zero values in order, then append the same number of zeroes.",
      hints=["Count non-zero values.", "Append len(numbers) - len(result) zeroes."],
      tests=[([[0, 1, 0, 3, 12]], [1, 3, 12, 0, 0]), ([[0, 0]], [0, 0]), ([[1, 2]], [1, 2])]),
    P("remove-duplicates", "Remove duplicates in order", "DSA", "intermediate",
      "Return a list with duplicates removed, keeping first occurrences in order.",
      examples=[{"input": "[1, 1, 2, 3, 3]", "output": "[1, 2, 3]", "explanation": "Later duplicates are dropped"}],
      starter="def solve(numbers):\n    ...\n",
      solution="def solve(numbers):\n    seen = set()\n    result = []\n    for number in numbers:\n        if number not in seen:\n            seen.add(number)\n            result.append(number)\n    return result\n",
      explanation="A set gives constant-time membership checks while the list preserves order.",
      hints=["Do not use set(numbers); it loses order.", "Track seen values in a set."],
      tests=[([[1, 1, 2, 3, 3]], [1, 2, 3]), ([[3, 1, 3, 2]], [3, 1, 2]), ([[1]], [1])]),
    P("factorial", "Factorial", "DSA", "beginner",
      "Return n! using recursion. By definition 0! = 1.",
      examples=[{"input": "5", "output": "120", "explanation": "5*4*3*2*1"}],
      starter="def solve(n):\n    ...\n",
      solution="def solve(n):\n    if n <= 1:\n        return 1\n    return n * solve(n - 1)\n",
      explanation="The base case returns 1 and each call multiplies n by the factorial of n-1.",
      hints=["Base case n <= 1.", "Recursive step n * solve(n - 1)."],
      tests=[([0], 1), ([5], 120), ([7], 5040)]),
    P("fibonacci", "Fibonacci with memoisation", "DSA", "intermediate",
      "Return the nth Fibonacci number where fib(0)=0 and fib(1)=1. Use memoisation so fib(60) is fast.",
      examples=[{"input": "10", "output": "55", "explanation": "0,1,1,2,3,5,8,13,21,34,55"}],
      starter="def solve(n, memo=None):\n    ...\n",
      solution="def solve(n, memo=None):\n    if memo is None:\n        memo = {}\n    if n in memo:\n        return memo[n]\n    if n < 2:\n        return n\n    memo[n] = solve(n - 1, memo) + solve(n - 2, memo)\n    return memo[n]\n",
      explanation="Caching each computed value removes the exponential recomputation of naive recursion.",
      hints=["Use memo=None, never a mutable default.", "Store results before returning."],
      tests=[([0], 0), ([10], 55), ([30], 832040)]),
    P("roman-to-int", "Roman to integer", "DSA", "advanced",
      "Convert a valid Roman numeral to an integer. Values are I=1, V=5, X=10, L=50, C=100, D=500, M=1000.",
      examples=[{"input": "LVIII", "output": "58", "explanation": "50 + 5 + 3"}],
      starter="def solve(s):\n    ...\n",
      solution="def solve(s):\n    values = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}\n    total = 0\n    for index, char in enumerate(s):\n        value = values[char]\n        if index + 1 < len(s) and value < values[s[index + 1]]:\n            total -= value\n        else:\n            total += value\n    return total\n",
      explanation="Subtractive notation appears when a smaller value precedes a larger one, so subtract in that case.",
      hints=["Compare each symbol with the next.", "Subtract when the current value is smaller."],
      tests=[(["III"], 3), (["LVIII"], 58), (["MCMXCIV"], 1994)]),
    P("gcd", "Greatest common divisor", "DSA", "intermediate",
      "Return the greatest common divisor of two positive integers using Euclid's algorithm.",
      examples=[{"input": "12, 18", "output": "6", "explanation": "6 divides both"}],
      starter="def solve(a, b):\n    ...\n",
      solution="def solve(a, b):\n    while b:\n        a, b = b, a % b\n    return a\n",
      explanation="Replacing (a, b) with (b, a % b) preserves the gcd and shrinks the problem until b is zero.",
      hints=["Loop while b is non-zero.", "Tuple assignment avoids a temporary variable."],
      tests=[([12, 18], 6), ([17, 5], 1), ([100, 75], 25)]),
    P("is-prime", "Prime check", "DSA", "intermediate",
      "Return True if n is a prime number, otherwise False. Handle 0 and 1 as non-prime.",
      examples=[{"input": "17", "output": "True", "explanation": "17 has no divisors other than 1 and itself"}],
      starter="def solve(n):\n    ...\n",
      solution="def solve(n):\n    if n < 2:\n        return False\n    divisor = 2\n    while divisor * divisor <= n:\n        if n % divisor == 0:\n            return False\n        divisor += 1\n    return True\n",
      explanation="It is enough to test divisors up to the square root; any larger factor pairs with a smaller one.",
      hints=["Return False for n < 2.", "Loop while divisor * divisor <= n."],
      tests=[([2], True), ([17], True), ([18], False), ([1], False)]),
]


def seed_problems(db) -> dict[str, CodingProblem]:
    existing = {p.slug: p for p in db.execute(select(CodingProblem)).scalars().all()}
    for order, data in enumerate(PROBLEMS):
        if data["slug"] in existing:
            continue
        problem = CodingProblem(order_index=order, **data)
        db.add(problem)
        existing[data["slug"]] = problem
    db.commit()
    return existing


PROJECTS = [
    {
        "slug": "expense-tracker",
        "title": "Expense Tracker",
        "subtitle": "A resilient CLI that persists real spending data",
        "level": "beginner",
        "week_number": 3,
        "skills": ["Python", "JSON", "Error handling"],
        "description": "Build a command-line expense tracker that records expenses, validates amounts, stores data as JSON and produces a monthly report. This is the first project where persistence and error handling matter more than clever code.",
        "requirements": [
            "Add an expense with amount, category, note and date",
            "List expenses with filters and totals",
            "Persist to JSON with atomic writes",
            "Validate amounts and reject malformed input without crashing",
            "Show a monthly summary by category",
            "Include at least 10 automated tests",
        ],
        "architecture": "A `models` module for dataclasses, a `storage` module for JSON read/write, a `reports` module for aggregation, and `main.py` for the CLI loop. Keep I/O at the edges so the core is testable.",
        "milestones": [
            {"title": "Model and validation", "detail": "Expense dataclass plus amount/category validation"},
            {"title": "Storage layer", "detail": "JSON persistence with a temp-file atomic replace"},
            {"title": "CLI commands", "detail": "add, list, delete, summary"},
            {"title": "Reports", "detail": "Monthly and per-category totals"},
            {"title": "Tests and README", "detail": "10+ tests and a usage walkthrough"},
        ],
        "resources": ["Days 13-18 lessons", "Python json and pathlib docs"],
        "xp_reward": 120,
    },
    {
        "slug": "student-management-system",
        "title": "Student Management System",
        "subtitle": "Objects, SQL and clean reporting",
        "level": "intermediate",
        "week_number": 4,
        "skills": ["Python", "OOP", "SQL"],
        "description": "Model students, courses and enrolments with classes and a SQLite database. Add enrollment rules, grade aggregation and a small reporting CLI, then publish it on GitHub with a professional README.",
        "requirements": [
            "Classes for Student, Course and Enrollment",
            "SQLite schema with primary and foreign keys",
            "Enroll and unenroll with capacity rules",
            "Average grade and pass-rate reports",
            "Input validation with clear errors",
            "Git repository with meaningful commits",
        ],
        "architecture": "Separate `domain` (classes and invariants), `repository` (SQL), and `cli` (presentation). The domain must not import the CLI.",
        "milestones": [
            {"title": "Domain model", "detail": "Classes and invariants"},
            {"title": "Database schema", "detail": "Tables, keys and seed data"},
            {"title": "Repository", "detail": "CRUD and join queries"},
            {"title": "Reports", "detail": "Averages, pass rates and exports"},
            {"title": "GitHub release", "detail": "README, tests and commits"},
        ],
        "resources": ["Days 19-24 lessons", "SQLite documentation"],
        "xp_reward": 160,
    },
    {
        "slug": "task-api",
        "title": "Secure Task API",
        "subtitle": "FastAPI, Pydantic and JWT from scratch",
        "level": "intermediate",
        "week_number": 6,
        "skills": ["FastAPI", "SQLAlchemy", "Security"],
        "description": "Ship a production-shaped task API with registration, login, per-user isolation, validation, pagination and tests. This project becomes the backend template for the capstone.",
        "requirements": [
            "Register and login with hashed passwords",
            "JWT-protected CRUD for tasks",
            "Pydantic request and response schemas",
            "Ownership checks on every read and write",
            "Pagination and filtering",
            "Tests proving cross-user isolation",
            "OpenAPI docs and a README",
        ],
        "architecture": "`routers/`, `schemas/`, `models/`, `services/` and a `deps.py` with current-user injection. Use SQLAlchemy sessions per request and Alembic for migrations.",
        "milestones": [
            {"title": "Project skeleton", "detail": "App factory, settings and database session"},
            {"title": "Auth", "detail": "Register, login, JWT dependency"},
            {"title": "Task CRUD", "detail": "Validated endpoints with ownership"},
            {"title": "Tests", "detail": "Pytest suite including isolation"},
            {"title": "Docs", "detail": "OpenAPI examples and deployment notes"},
        ],
        "resources": ["Days 31-36 lessons"],
        "xp_reward": 220,
    },
    {
        "slug": "ai-mentor-cli",
        "title": "AI Mentor CLI",
        "subtitle": "A provider-agnostic LLM assistant with memory",
        "level": "intermediate",
        "week_number": 7,
        "skills": ["LLMs", "Prompting", "Python"],
        "description": "Build a command-line mentor that keeps conversation history, uses a structured system prompt, streams responses, handles provider failures and tracks token usage.",
        "requirements": [
            "Provider abstraction with Gemini and a local fallback",
            "System prompt with beginner/technical modes",
            "Conversation memory with a token budget",
            "Retry and timeout handling",
            "Structured output validation for at least one command",
            "Cost and latency logging",
        ],
        "architecture": "`providers/` for API clients, `prompts/` for versioned templates, `session.py` for history, and `cli.py` for commands. Keys come from the environment only.",
        "milestones": [
            {"title": "Provider layer", "detail": "One interface, two implementations"},
            {"title": "Prompt system", "detail": "Versioned prompts and modes"},
            {"title": "Memory", "detail": "History with a token budget"},
            {"title": "Resilience", "detail": "Timeouts, retries and fallback"},
            {"title": "Telemetry", "detail": "Token and latency logging"},
        ],
        "resources": ["Days 37-41 lessons"],
        "xp_reward": 200,
    },
    {
        "slug": "document-qa",
        "title": "Document Q&A",
        "subtitle": "A grounded RAG service with citations",
        "level": "advanced",
        "week_number": 8,
        "skills": ["RAG", "Embeddings", "FastAPI"],
        "description": "Ingest documents, chunk and embed them, retrieve relevant passages and answer with validated citations. Include a refusal path and an evaluation set of real questions.",
        "requirements": [
            "Upload and parse text or PDF documents",
            "Chunk with overlap and metadata",
            "Store embeddings in PostgreSQL with pgvector",
            "Retrieve with owner filtering",
            "Answer with validated citations and refusal",
            "Evaluation set with recall@5 and faithfulness",
        ],
        "architecture": "An ingestion pipeline, a retrieval service, a generation service and an API layer. Keep ingestion idempotent with content hashes.",
        "milestones": [
            {"title": "Ingestion", "detail": "Parse, clean and chunk"},
            {"title": "Embedding index", "detail": "pgvector schema and upsert"},
            {"title": "Grounded answers", "detail": "Prompt, citations and refusal"},
            {"title": "Evaluation", "detail": "30-question golden set and metrics"},
            {"title": "Hardening", "detail": "Quotas, logging and latency"},
        ],
        "resources": ["Days 42-44 lessons"],
        "xp_reward": 280,
    },
    {
        "slug": "capstone-document-intelligence",
        "title": "Capstone: Document Intelligence Platform",
        "subtitle": "The enterprise system that proves you are hireable",
        "level": "capstone",
        "week_number": 8,
        "skills": ["FastAPI", "RAG", "Agents", "Evaluation", "DevOps"],
        "description": "Ship the full platform: authentication, private document workspaces, RAG with citations, a bounded agent with search/compare/draft tools, evaluation dashboards, admin controls and deployment documentation.",
        "requirements": [
            "JWT auth with strict per-user isolation",
            "Document upload, parsing, chunking and versioning",
            "pgvector retrieval with metadata filters",
            "Grounded answers with citation validation and refusal",
            "Bounded agent with approvals for write actions",
            "Evaluation suite with recall, faithfulness and latency",
            "Admin CRUD and usage analytics",
            "Responsive UI with no dead navigation",
            "Docker Compose, migrations and a README",
            "End-to-end tests covering the critical paths",
        ],
        "architecture": "React/Vite frontend, FastAPI backend, PostgreSQL + pgvector, object storage for source files, Judge0 for code execution, and a provider layer for Gemini. Separate ingestion workers from request handlers.",
        "milestones": [
            {"title": "Foundation", "detail": "Auth, database, CI and design system"},
            {"title": "Documents", "detail": "Upload, parse and chunk with metadata"},
            {"title": "Retrieval", "detail": "Embeddings, pgvector and filtered search"},
            {"title": "Answers", "detail": "Citations, refusals and the tutor agent"},
            {"title": "Evaluation", "detail": "Golden set, metrics and dashboards"},
            {"title": "Release", "detail": "Docker, migrations, README and demo"},
        ],
        "resources": ["All weeks", "Day 45 capstone brief"],
        "xp_reward": 500,
        "is_capstone": True,
    },
]


def seed_projects(db) -> dict[str, Project]:
    existing = {p.slug: p for p in db.execute(select(Project)).scalars().all()}
    for order, data in enumerate(PROJECTS):
        if data["slug"] in existing:
            continue
        project = Project(order_index=order, **data)
        db.add(project)
        existing[data["slug"]] = project
    db.commit()
    return existing


ACHIEVEMENTS = [
    ("first-step", "First Step", "Complete your first study day.", "rocket", "bronze", 25, {"type": "day_complete", "day": 1}),
    ("week-one", "Foundation Laid", "Complete every lesson in Week 1.", "layers", "bronze", 60, {"type": "week_complete", "week": 1}),
    ("week-four", "Systems Thinker", "Complete every lesson through Week 4.", "cpu", "silver", 120, {"type": "week_complete", "week": 4}),
    ("streak-three", "Momentum", "Study three days in a row, Sundays excepted.", "flame", "bronze", 50, {"type": "metric", "metric": "streak", "gte": 3}),
    ("streak-seven", "Unstoppable", "Maintain a seven-day study streak.", "flame", "gold", 120, {"type": "metric", "metric": "streak", "gte": 7}),
    ("problem-ten", "Problem Solver", "Solve ten coding problems.", "code", "silver", 90, {"type": "metric", "metric": "problems_solved", "gte": 10}),
    ("problem-twenty-five", "Arena Regular", "Solve twenty-five coding problems.", "swords", "gold", 180, {"type": "metric", "metric": "problems_solved", "gte": 25}),
    ("quiz-ace", "Precision", "Reach a 90% average on assessments.", "target", "gold", 120, {"type": "metric", "metric": "assessment_average", "gte": 90}),
    ("python-strong", "Python Confident", "Reach 75% mastery in Python.", "terminal", "silver", 100, {"type": "skill", "skill": "Python", "gte": 0.75}),
    ("rag-builder", "Retrieval Builder", "Reach 70% mastery in RAG.", "search", "gold", 150, {"type": "skill", "skill": "RAG", "gte": 0.7}),
    ("capstone", "Capstone Shipped", "Complete every project, including the capstone.", "trophy", "platinum", 400, {"type": "metric", "metric": "projects_completed", "gte": 6}),
]


def seed_achievements(db) -> None:
    existing = {a.slug for a in db.execute(select(Achievement)).scalars().all()}
    for order, (slug, title, description, icon, tier, xp, criteria) in enumerate(ACHIEVEMENTS):
        if slug in existing:
            continue
        db.add(
            Achievement(
                slug=slug,
                title=title,
                description=description,
                icon=icon,
                tier=tier,
                xp_reward=xp,
                criteria=criteria,
                order_index=order,
            )
        )
    db.commit()


def seed_assessments(db, problems: dict[str, CodingProblem]) -> None:
    if db.execute(select(Assessment)).scalars().first():
        return
    weekly_problem = {
        1: "sum-two-numbers",
        2: "word-frequency",
        3: "two-sum",
        4: "merge-sorted-lists",
        5: "binary-search",
        6: "valid-parentheses",
        7: "count-pairs",
        8: "longest-common-prefix",
    }
    for week in WEEKS:
        number = week["week"]
        questions = db.execute(
            select(LessonQuestion)
            .join(Lesson, LessonQuestion.lesson_id == Lesson.id)
            .where(Lesson.day_number.between((number - 1) * 6 + 1, number * 6))
            .order_by(Lesson.day_number, LessonQuestion.order_index)
        ).scalars().all()
        selected = questions[::2][:15]
        assessment = Assessment(
            slug=f"week-{number}-mastery",
            kind="weekly",
            week_number=number,
            title=f"Week {number} mastery check",
            description=(
                f"A timed check covering {week['title'].lower()}. Score 75% or higher to pass; "
                "you can retake it after reviewing the explanations."
            ),
            duration_minutes=35,
            pass_threshold=0.75,
            coding_problem_id=problems[weekly_problem[number]].id,
            config={"questions": len(selected), "coding_required": True},
        )
        db.add(assessment)
        db.flush()
        for index, question in enumerate(selected):
            db.add(
                AssessmentQuestion(
                    assessment_id=assessment.id,
                    source_question_id=question.id,
                    kind=question.kind,
                    prompt=question.prompt,
                    options=question.options,
                    answer=question.answer,
                    explanation=question.explanation,
                    misconception=question.misconception,
                    concept=question.concept,
                    skill=question.skill,
                    difficulty=question.difficulty,
                    points=1.0,
                    order_index=index,
                )
            )
    db.commit()


def _user(db, email: str, password: str, display_name: str, role: str) -> User:
    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if user:
        return user
    user = User(
        email=email,
        password_hash=hash_password(password),
        role=role,
        is_active=True,
        email_verified=True,
        last_login_at=utcnow(),
    )
    db.add(user)
    db.flush()
    db.add(
        UserProfile(
            user_id=user.id,
            display_name=display_name,
            target_role="AI Engineer",
            daily_minutes=120,
            weekly_goal_hours=10.0,
            start_date=date(2026, 12, 10),
            onboarding_completed=True,
            preferences={"theme": "midnight", "reminders": True},
        )
    )
    db.commit()
    db.refresh(user)
    return user


def seed_demo_data(db, demo: User) -> None:
    if db.execute(select(LearningProgress).where(LearningProgress.user_id == demo.id)).scalars().first():
        return
    lessons = {l.day_number: l for l in db.execute(select(Lesson)).scalars().all()}
    questions = {
        q.lesson_id: q
        for q in db.execute(select(LessonQuestion).order_by(LessonQuestion.order_index)).scalars().all()
    }
    today = date.today()
    study_dates = []
    cursor = today - timedelta(days=13)
    while cursor <= today:
        if cursor.weekday() != 6:
            study_dates.append(cursor)
        cursor += timedelta(days=1)

    for day in range(1, 9):
        lesson = lessons[day]
        completed_at = datetime.combine(study_dates[min(day - 1, len(study_dates) - 1)], datetime.min.time()) + timedelta(hours=19, minutes=30)
        progress = LearningProgress(
            user_id=demo.id,
            lesson_id=lesson.id,
            status="completed",
            progress_pct=100,
            time_spent_seconds=6600 + day * 120,
            last_section="summary",
            started_at=completed_at - timedelta(hours=2),
            last_viewed_at=completed_at,
            completed_at=completed_at,
        )
        db.add(progress)
        day_questions = [q for q in questions.values() if q.lesson_id == lesson.id][:5]
        for index, question in enumerate(day_questions):
            correct = not (day in {4, 7} and index == 2)
            db.add(
                QuestionAttempt(
                    user_id=demo.id,
                    question_id=question.id,
                    lesson_id=lesson.id,
                    context="lesson",
                    answer={"index": question.answer.get("index", 0)},
                    is_correct=correct,
                    concept=question.concept,
                )
            )
        db.add(
            LearningActivity(
                user_id=demo.id,
                kind="lesson",
                ref_id=lesson.id,
                title=f"Completed Day {day}: {lesson.title}",
                detail="Finished all teaching sections and understanding checks.",
                minutes=110,
                xp=80,
                accuracy=0.82,
                activity_date=completed_at.date(),
                occurred_at=completed_at,
                meta={"day": day},
            )
        )

    lesson9 = lessons[9]
    db.add(
        LearningProgress(
            user_id=demo.id,
            lesson_id=lesson9.id,
            status="in_progress",
            progress_pct=45,
            time_spent_seconds=2400,
            last_section="example",
            started_at=utcnow() - timedelta(hours=3),
            last_viewed_at=utcnow() - timedelta(minutes=20),
            completed_at=None,
        )
    )

    for offset, day in enumerate(range(1, 9)):
        lesson = lessons[day]
        db.add(
            LearningActivity(
                user_id=demo.id,
                kind="practice",
                ref_id=lesson.id,
                title=f"Practice: {lesson.title}",
                detail="Solved the guided practice and one arena problem.",
                minutes=25,
                xp=35,
                activity_date=study_dates[min(offset, len(study_dates) - 1)],
                occurred_at=datetime.combine(study_dates[min(offset, len(study_dates) - 1)], datetime.min.time()) + timedelta(hours=20, minutes=15),
                meta={"day": day},
            )
        )

    quiz = QuizAttempt(
        user_id=demo.id,
        lesson_id=lessons[7].id,
        kind="daily",
        title="Day 7 knowledge check",
        score=4,
        max_score=5,
        accuracy=0.8,
        passed=True,
        answers=[],
        weak_topics=[],
        feedback="Strong work. Review string slicing once more.",
        time_taken_seconds=420,
        started_at=utcnow() - timedelta(days=5, minutes=12),
        completed_at=utcnow() - timedelta(days=5),
    )
    db.add(quiz)
    assessment = db.execute(select(Assessment).where(Assessment.slug == "week-1-mastery")).scalar_one_or_none()
    if assessment:
        db.add(
            QuizAttempt(
                user_id=demo.id,
                assessment_id=assessment.id,
                kind="weekly",
                title=assessment.title,
                score=13,
                max_score=15,
                accuracy=0.8667,
                passed=True,
                answers=[],
                weak_topics=[],
                feedback="Passed with room to spare.",
                time_taken_seconds=1320,
                started_at=utcnow() - timedelta(days=3, minutes=22),
                completed_at=utcnow() - timedelta(days=3),
            )
        )

    skill_values = {
        "Python": 0.84,
        "DSA": 0.58,
        "SQL": 0.66,
        "Backend": 0.42,
        "Machine Learning": 0.31,
        "LLMs": 0.28,
        "Embeddings": 0.2,
        "RAG": 0.15,
        "AI Agents": 0.1,
    }
    for skill, value in skill_values.items():
        db.add(
            SkillMastery(
                user_id=demo.id,
                skill=skill,
                mastery=value,
                attempts=18 if skill == "Python" else 6,
                correct=15 if skill == "Python" else 3,
                evidence={"seeded": True},
            )
        )

    accepted_problems = ["sum-two-numbers", "even-or-odd", "reverse-string", "is-palindrome", "two-sum"]
    for slug in accepted_problems:
        problem = db.execute(select(CodingProblem).where(CodingProblem.slug == slug)).scalar_one_or_none()
        if not problem:
            continue
        db.add(
            CodingSubmission(
                user_id=demo.id,
                problem_id=problem.id,
                code=problem.solution_code,
                language="python",
                status="accepted",
                passed=len(problem.test_cases or []),
                total=len(problem.test_cases or []),
                test_results=[],
                runtime_ms=42,
                memory_kb=9200,
                source="arena",
            )
        )

    for slug, completed in (("expense-tracker", [0, 1, 2, 3, 4]), ("task-api", [0, 1])):
        project = db.execute(select(Project).where(Project.slug == slug)).scalar_one_or_none()
        if not project:
            continue
        db.add(
            ProjectProgress(
                user_id=demo.id,
                project_id=project.id,
                status="completed" if len(completed) == len(project.milestones) else "in_progress",
                completed_milestones=completed,
                repo_url=f"https://github.com/demo/{slug}",
                notes="Seeded demo progress.",
                completed_at=utcnow() - timedelta(days=2) if len(completed) == len(project.milestones) else None,
            )
        )

    activity_base = [
        ("study", "Focused study session", 95, 70),
        ("practice", "Practice lab", 35, 40),
        ("debug", "Debugging clinic", 20, 25),
        ("quiz", "Knowledge check", 15, 30),
    ]
    for index, day in enumerate(study_dates[-7:]):
        kind, title, minutes, xp = activity_base[index % len(activity_base)]
        db.add(
            LearningActivity(
                user_id=demo.id,
                kind=kind,
                title=title,
                detail="Seeded learning activity from the demo workspace.",
                minutes=minutes,
                xp=xp,
                activity_date=day,
                occurred_at=datetime.combine(day, datetime.min.time()) + timedelta(hours=18 + index % 3),
                meta={"seeded": True},
            )
        )

    profile = demo.profile
    profile.xp = 1260
    profile.longest_streak = 8
    profile.last_active_date = today
    db.commit()
    refresh_streak(db, demo)
    evaluate_achievements(db, demo)
    db.commit()


def seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        seed_curriculum(db)
        problems = seed_problems(db)
        seed_projects(db)
        seed_achievements(db)
        seed_assessments(db, problems)
        from .config import settings

        if settings.seed_accounts:
            _user(db, settings.seed_admin_email, settings.seed_admin_password, "Platform Admin", "admin")
            demo = _user(db, settings.seed_demo_email, settings.seed_demo_password, "Ada Sharma", "student")
            if settings.seed_demo_data:
                seed_demo_data(db, demo)
            if not settings.is_production:
                print(f"Admin: {settings.seed_admin_email} / {settings.seed_admin_password}")
                print(f"Demo:  {settings.seed_demo_email} / {settings.seed_demo_password}")
        elif not settings.is_production:
            print("Seed accounts disabled by SEED_ACCOUNTS=false")
        print("Seed complete.")
        print(f"Lessons: {len(db.execute(select(Lesson)).scalars().all())}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
