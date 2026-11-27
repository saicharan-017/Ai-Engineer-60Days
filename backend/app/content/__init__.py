"""Loads and validates the complete 45-day curriculum."""
from __future__ import annotations

from .schema import WEEKS, build_sections, study_dates
from .week1 import DAYS as WEEK_1
from .week2 import DAYS as WEEK_2
from .week3 import DAYS as WEEK_3
from .week4 import DAYS as WEEK_4
from .week5 import DAYS as WEEK_5
from .week6 import DAYS as WEEK_6
from .week7 import DAYS as WEEK_7
from .week8 import DAYS as WEEK_8

ALL_DAYS: list[dict] = sorted(
    WEEK_1 + WEEK_2 + WEEK_3 + WEEK_4 + WEEK_5 + WEEK_6 + WEEK_7 + WEEK_8,
    key=lambda lesson: lesson["day"],
)

WEEK_BY_NUMBER = {week["week"]: week for week in WEEKS}
DATES = study_dates()


def _validate() -> None:
    numbers = [lesson["day"] for lesson in ALL_DAYS]
    if numbers != list(range(1, 46)):
        missing = sorted(set(range(1, 46)) - set(numbers))
        raise ValueError(f"Curriculum must contain days 1-45 exactly once; missing={missing}")
    for lesson in ALL_DAYS:
        if lesson["week"] != (lesson["day"] - 1) // 6 + 1:
            raise ValueError(f"Day {lesson['day']} is in the wrong week")
        if len(lesson["questions"]) != 5:
            raise ValueError(f"Day {lesson['day']} must have five questions")
    if DATES[-1].isoformat() != "2027-01-30":
        raise ValueError("Curriculum must end on 2027-01-30")


def load_curriculum() -> list[dict]:
    """Return every lesson enriched with dates, week metadata and rendered sections."""
    curriculum: list[dict] = []
    for index, lesson in enumerate(ALL_DAYS):
        week = WEEK_BY_NUMBER[lesson["week"]]
        enriched = dict(lesson)
        enriched["date"] = DATES[index].isoformat()
        enriched["date_label"] = DATES[index].strftime("%a %d %b %Y")
        enriched["week_title"] = week["title"]
        enriched["week_summary"] = week["summary"]
        enriched["week_objectives"] = week["objectives"]
        enriched["sections"] = build_sections(lesson)
        enriched["estimated_minutes"] = 120
        curriculum.append(enriched)
    return curriculum


CURRICULUM = load_curriculum()
CURRICULUM_BY_DAY = {lesson["day"]: lesson for lesson in CURRICULUM}

__all__ = [
    "ALL_DAYS",
    "CURRICULUM",
    "CURRICULUM_BY_DAY",
    "DATES",
    "WEEKS",
    "WEEK_BY_NUMBER",
    "load_curriculum",
]
