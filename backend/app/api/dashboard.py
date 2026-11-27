from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import (
    Assessment,
    CodingProblem,
    Lesson,
    Module,
    Project,
    ProjectProgress,
    QuizAttempt,
    User,
)
from ..schemas import week_number_for_day
from ..services.progress import dashboard_payload, get_profile
from .helpers import serialize_assessment, serialize_lesson, serialize_problem, serialize_project

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard")
def dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    payload = dashboard_payload(db, user)
    profile = get_profile(db, user)
    week = payload["course"]["current_week"]
    module = db.execute(select(Module).where(Module.week_number == week)).scalar_one_or_none()
    if module:
        week_lessons = sorted(module.lessons, key=lambda lesson: lesson.day_number)
        payload["week_plan"] = {
            "week": module.week_number,
            "title": module.title,
            "summary": module.summary,
            "objectives": module.objectives or [],
            "lessons": [serialize_lesson(db, user, lesson) for lesson in week_lessons],
        }
    assessment = db.execute(
        select(Assessment).where(Assessment.week_number == week, Assessment.kind == "weekly")
    ).scalar_one_or_none()
    payload["weekly_assessment"] = serialize_assessment(db, user.id, assessment) if assessment else None
    daily_problem = db.execute(
        select(CodingProblem).where(CodingProblem.is_daily.is_(True), CodingProblem.is_published.is_(True)).order_by(CodingProblem.order_index)
    ).scalars().first()
    payload["daily_problem"] = serialize_problem(daily_problem) if daily_problem else None
    projects = db.execute(select(Project).order_by(Project.order_index)).scalars().all()
    progress_rows = {
        row.project_id: row
        for row in db.execute(select(ProjectProgress).where(ProjectProgress.user_id == user.id)).scalars().all()
    }
    next_project = next(
        (project for project in projects if not progress_rows.get(project.id) or progress_rows[project.id].status != "completed"),
        projects[-1] if projects else None,
    )
    payload["featured_project"] = serialize_project(next_project, progress_rows.get(next_project.id)) if next_project else None
    recent_quiz = db.execute(
        select(QuizAttempt)
        .where(QuizAttempt.user_id == user.id, QuizAttempt.completed_at.is_not(None))
        .order_by(QuizAttempt.completed_at.desc())
    ).scalars().first()
    payload["latest_result"] = (
        {
            "title": recent_quiz.title,
            "kind": recent_quiz.kind,
            "accuracy": round(recent_quiz.accuracy * 100),
            "passed": recent_quiz.passed,
            "feedback": recent_quiz.feedback,
        }
        if recent_quiz
        else None
    )
    payload["coach_note"] = _coach_note(payload, profile)
    return payload


def _coach_note(payload: dict, profile) -> str:
    completion = payload["metrics"]["completion_pct"]
    weak = payload.get("weak_areas") or []
    if completion == 0:
        return "Start with Day 1. Read one section, run one line of code, and answer one check — momentum comes from small wins."
    if weak:
        return f"Your fastest improvement right now is repairing {weak[0]['concept']}. Revisit the linked lesson before adding new material."
    if profile.streak >= 3:
        return f"{profile.streak} study days in a row. Protect the routine: finish today's lesson before the harder practice."
    return "Finish today's lesson checks before the practice lab. Understanding first, speed second."
