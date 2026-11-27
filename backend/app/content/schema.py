"""Authoring helpers for the 45-day curriculum.

Each lesson is structured rather than free-form so every day contains the full
teaching sequence: concept, motivation, real-world use, analogy, mechanics,
syntax, worked example with line-by-line explanation, output, mistakes,
debugging, practice, revision and checks for understanding.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any


def Q(
    kind: str,
    prompt: str,
    *,
    options: list[str] | None = None,
    correct: int | None = None,
    accept: list[str] | None = None,
    keywords: list[str] | None = None,
    contains: list[str] | None = None,
    not_contains: list[str] | None = None,
    explanation: str,
    misconception: str = "",
    concept: str,
    difficulty: str = "easy",
    anchor: int = 6,
    skill: str = "Python",
) -> dict:
    if options is not None:
        answer: dict[str, Any] = {"index": correct if correct is not None else 0}
    elif accept is not None:
        answer = {"accept": accept, "keywords": keywords or []}
    elif contains is not None:
        answer = {"contains": contains, "not_contains": not_contains or []}
    else:
        answer = {"accept": ["yes"], "keywords": []}
    return {
        "kind": kind,
        "prompt": prompt,
        "options": options or [],
        "answer": answer,
        "explanation": explanation,
        "misconception": misconception,
        "concept": concept,
        "difficulty": difficulty,
        "anchor_order": anchor,
        "skill": skill,
    }


def _bullets(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items)


def build_sections(day: dict) -> list[dict]:
    language = day.get("language", "python")
    mistakes_body = "\n\n".join(
        f"**Mistake {i + 1}:** `{wrong}`\n\nWhy it fails: {why}\n\nFix: {fix}"
        for i, (wrong, why, fix) in enumerate(day["mistakes"])
    )
    debug_code, debug_error, debug_diagnosis, debug_fix = day["debug"]
    practice_prompt, practice_starter, practice_hints, practice_expected = day["practice"]
    line_by_line = "\n".join(f"{i + 1}. {line}" for i, line in enumerate(day["line_by_line"]))
    mechanics = "\n".join(f"{i + 1}. {step}" for i, step in enumerate(day["mechanics"]))

    sections = [
        {
            "kind": "concept",
            "title": "What it is and why it matters",
            "body": (
                f"{day['concept']}\n\n"
                f"**Why we need it.** {day['why']}\n\n"
                f"**Where it shows up in real applications.** {day['real_world']}"
            ),
        },
        {
            "kind": "analogy",
            "title": "A simple analogy",
            "body": day["analogy"],
        },
        {
            "kind": "mechanics",
            "title": "How it works, step by step",
            "body": mechanics,
        },
        {
            "kind": "syntax",
            "title": "Syntax and rules",
            "body": day["syntax_note"],
            "code": day["syntax"],
        },
        {
            "kind": "example",
            "title": f"Worked example — {day['example_title']}",
            "body": f"**Line by line:**\n\n{line_by_line}\n\n{day.get('example_note', '')}",
            "code": day["example_code"],
            "output": day["output"],
        },
        {
            "kind": "mistakes",
            "title": "Common mistakes (and the fix)",
            "body": mistakes_body,
        },
        {
            "kind": "debug",
            "title": "Debugging clinic",
            "body": (
                f"**The broken code**\n\n```{language}\n{debug_code}\n```\n\n"
                f"**The error**\n\n```\n{debug_error}\n```\n\n"
                f"**What is really happening.** {debug_diagnosis}\n\n"
                f"**The fix.** {debug_fix}"
            ),
        },
        {
            "kind": "practice",
            "title": "Practice with guidance",
            "body": (
                f"**Your task.** {practice_prompt}\n\n"
                f"**Starter code**\n\n```{language}\n{practice_starter}\n```\n\n"
                f"**Hints**\n\n{_bullets(practice_hints)}\n\n"
                f"**Expected behaviour.** {practice_expected}"
            ),
            "code": practice_starter,
            "output": practice_expected,
        },
        {
            "kind": "summary",
            "title": "Revision and assignment",
            "body": f"**Key takeaways**\n\n{_bullets(day['summary'])}\n\n**Assignment.** {day['assignment']}",
        },
    ]
    for extra in day.get("extra", []) or []:
        sections.insert(
            len(sections) - 2,
            {
                "kind": extra.get("kind", "example"),
                "title": extra["title"],
                "body": extra.get("body", ""),
                "code": extra.get("code"),
                "output": extra.get("output"),
            },
        )
    for index, section in enumerate(sections):
        section["order_index"] = index
        section["language"] = language
        section["est_minutes"] = 8
    return sections


def L(
    *,
    day: int,
    week: int,
    title: str,
    goal: str,
    concept: str,
    why: str,
    real_world: str,
    analogy: str,
    mechanics: list[str],
    syntax: str,
    syntax_note: str,
    example_title: str,
    example_code: str,
    line_by_line: list[str],
    output: str,
    mistakes: list[tuple[str, str, str]],
    debug: tuple[str, str, str, str],
    practice: tuple[str, str, list[str], str],
    summary: list[str],
    assignment: str,
    questions: list[dict],
    objectives: list[str] | None = None,
    skills: list[str] | None = None,
    example_note: str = "",
    extra: list[dict] | None = None,
    language: str = "python",
) -> dict:
    return {
        "day": day,
        "language": language,
        "week": week,
        "title": title,
        "goal": goal,
        "objectives": objectives or [goal],
        "skills": skills or ["Python"],
        "concept": concept,
        "why": why,
        "real_world": real_world,
        "analogy": analogy,
        "mechanics": mechanics,
        "syntax": syntax,
        "syntax_note": syntax_note,
        "example_title": example_title,
        "example_code": example_code,
        "line_by_line": line_by_line,
        "output": output,
        "example_note": example_note,
        "mistakes": mistakes,
        "debug": debug,
        "practice": practice,
        "summary": summary,
        "assignment": assignment,
        "questions": questions,
        "extra": extra or [],
    }


def study_dates() -> list[date]:
    """45 study dates from Dec 10 2026 to Jan 30 2027, skipping Sundays."""
    cursor = date(2026, 12, 10)
    result: list[date] = []
    while len(result) < 45:
        if cursor.weekday() != 6:
            result.append(cursor)
        cursor += timedelta(days=1)
    return result


WEEKS = [
    {
        "week": 1,
        "title": "Python foundations",
        "summary": "Set up Python and learn to store, compare and branch on real data.",
        "objectives": [
            "Run Python programs confidently",
            "Use variables, data types and operators",
            "Make decisions with if/elif/else",
            "Read and fix your first errors",
        ],
    },
    {
        "week": 2,
        "title": "Control flow and collections",
        "summary": "Loop over data and use Python's core collections to solve real problems.",
        "objectives": [
            "Write for and while loops",
            "Work with strings, lists, tuples and sets",
            "Model records with dictionaries",
            "Build a word-frequency mini project",
        ],
    },
    {
        "week": 3,
        "title": "Functions, files and resilience",
        "summary": "Turn logic into reusable functions and persist data safely.",
        "objectives": [
            "Design functions with clear inputs and returns",
            "Use comprehensions and the standard library",
            "Read/write files and JSON",
            "Handle exceptions and build the Expense Tracker",
        ],
    },
    {
        "week": 4,
        "title": "OOP, Git and SQL",
        "summary": "Model systems with objects, collaborate with Git and query relational data.",
        "objectives": [
            "Design classes and inheritance",
            "Apply encapsulation and abstraction",
            "Use Git and GitHub workflows",
            "Write SELECT queries with filters and aggregates",
        ],
    },
    {
        "week": 5,
        "title": "SQL joins and DSA",
        "summary": "Join relational data and build the algorithmic thinking interviews test.",
        "objectives": [
            "Write joins and reason about relationships",
            "Analyse time and space complexity",
            "Use two pointers and hash maps",
            "Implement searching, sorting and recursion",
        ],
    },
    {
        "week": 6,
        "title": "Backend engineering",
        "summary": "Build secure, tested APIs with FastAPI, PostgreSQL and JWT authentication.",
        "objectives": [
            "Explain HTTP and REST",
            "Build CRUD endpoints with Pydantic",
            "Model data with SQLAlchemy and PostgreSQL",
            "Implement JWT auth and ownership checks",
        ],
    },
    {
        "week": 7,
        "title": "AI and LLM foundations",
        "summary": "Understand modern AI systems and build with LLM APIs and embeddings.",
        "objectives": [
            "Distinguish ML, deep learning and GenAI",
            "Reason about transformers, tokens and context",
            "Engineer reliable prompts",
            "Call an LLM API and generate embeddings",
        ],
    },
    {
        "week": 8,
        "title": "RAG, agents and capstone",
        "summary": "Ship a grounded document-intelligence platform with retrieval and agents.",
        "objectives": [
            "Build a vector retrieval layer",
            "Design, evaluate and harden a RAG pipeline",
            "Use tools and bounded agents",
            "Complete the enterprise capstone",
        ],
    },
]
