"""Shared API serializers and small query helpers."""
from __future__ import annotations

from datetime import date
from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import (
    AIMentorConversation,
    AIMentorMessage,
    Assessment,
    AssessmentQuestion,
    CodingProblem,
    Lesson,
    LearningProgress,
    Project,
    ProjectProgress,
    QuizAttempt,
    User,
)
from ..schemas import level_from_xp, week_number_for_day
from ..services.grading import public_question
from ..services.progress import canonical_skill, get_profile, lesson_status


def iso(value) -> str | None:
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


def get_lesson(db: Session, day: int) -> Lesson:
    lesson = db.execute(select(Lesson).where(Lesson.day_number == day)).scalar_one_or_none()
    if not lesson:
        raise HTTPException(status_code=404, detail=f"Day {day} was not found")
    return lesson


def lesson_module_week(lesson: Lesson) -> int:
    return lesson.module.week_number if lesson.module else week_number_for_day(lesson.day_number)


def progress_for(db: Session, user_id: int, lesson_id: int) -> LearningProgress | None:
    return db.execute(
        select(LearningProgress).where(
            LearningProgress.user_id == user_id, LearningProgress.lesson_id == lesson_id
        )
    ).scalar_one_or_none()


def serialize_section(section) -> dict:
    return {
        "id": section.id,
        "kind": section.kind,
        "title": section.title,
        "body": section.body,
        "code": section.code,
        "output": section.output,
        "language": section.language,
        "order_index": section.order_index,
        "est_minutes": section.est_minutes,
    }


def serialize_lesson(
    db: Session,
    user: User,
    lesson: Lesson,
    *,
    include_sections: bool = False,
    include_questions: bool = False,
) -> dict:
    progress = progress_for(db, user.id, lesson.id)
    data: dict[str, Any] = {
        "id": lesson.id,
        "day": lesson.day_number,
        "week": lesson_module_week(lesson),
        "title": lesson.title,
        "summary": lesson.summary,
        "goal": lesson.goal,
        "objectives": lesson.objectives or [],
        "skills": lesson.skills or [],
        "estimated_minutes": lesson.estimated_minutes,
        "study_date": iso(lesson.study_date),
        "is_published": lesson.is_published,
        "status": lesson_status(db, user.id, lesson),
        "progress_pct": progress.progress_pct if progress else 0,
        "time_spent_seconds": progress.time_spent_seconds if progress else 0,
        "last_section": progress.last_section if progress else None,
        "completed_at": iso(progress.completed_at) if progress else None,
        "question_count": len(lesson.questions),
        "section_count": len(lesson.sections),
    }
    if include_sections:
        data["sections"] = [serialize_section(section) for section in lesson.sections]
    if include_questions:
        data["questions"] = [public_question(question) for question in lesson.questions]
    return data


def serialize_problem(problem: CodingProblem, *, include_solution: bool = False) -> dict:
    data = {
        "id": problem.id,
        "slug": problem.slug,
        "title": problem.title,
        "category": problem.category,
        "difficulty": problem.difficulty,
        "statement": problem.statement,
        "input_format": problem.input_format,
        "output_format": problem.output_format,
        "constraints": problem.constraints,
        "examples": problem.examples or [],
        "starter_code": problem.starter_code,
        "hints": problem.hints or [],
        "mode": problem.mode,
        "function_name": problem.function_name,
        "time_limit_seconds": problem.time_limit_seconds,
        "memory_limit_kb": problem.memory_limit_kb,
        "skill": canonical_skill(problem.skill),
        "week_number": problem.week_number,
        "xp_reward": problem.xp_reward,
        "is_daily": problem.is_daily,
        "is_practice": problem.is_practice,
        "is_published": problem.is_published,
        "test_count": len(problem.test_cases or []),
        "order_index": problem.order_index,
    }
    if include_solution:
        data["solution_code"] = problem.solution_code
        data["solution_explanation"] = problem.solution_explanation
        data["test_cases"] = problem.test_cases or []
    return data


def public_test_results(results: list[dict]) -> list[dict]:
    """Never leak hidden inputs or expected values to the browser."""
    out = []
    for item in results or []:
        hidden = bool(item.get("hidden", True))
        row = {
            "index": item.get("index", 0),
            "passed": bool(item.get("passed")),
            "hidden": hidden,
            "runtime_ms": item.get("runtime_ms"),
            "memory_kb": item.get("memory_kb"),
            "error": (item.get("error") or "")[:1500] if item.get("error") else None,
        }
        if hidden:
            row["input"] = "Hidden test"
            row["expected"] = "Hidden"
            row["actual"] = "Correct" if item.get("passed") else "Not matched"
        else:
            row["input"] = item.get("input")
            row["expected"] = item.get("expected")
            row["actual"] = item.get("actual")
        out.append(row)
    return out


def serialize_submission(submission, *, include_code: bool = False) -> dict:
    data = {
        "id": submission.id,
        "problem_id": submission.problem_id,
        "problem_slug": submission.problem.slug if submission.problem else None,
        "problem_title": submission.problem.title if submission.problem else None,
        "status": submission.status,
        "passed": submission.passed,
        "total": submission.total,
        "runtime_ms": submission.runtime_ms,
        "memory_kb": submission.memory_kb,
        "error": submission.error,
        "source": submission.source,
        "language": submission.language,
        "created_at": iso(submission.created_at),
        "test_results": public_test_results(submission.test_results or []),
    }
    if include_code:
        data["code"] = submission.code
    return data


def serialize_assessment(db: Session, user_id: int, assessment: Assessment, *, detail: bool = False) -> dict:
    attempts = db.execute(
        select(QuizAttempt)
        .where(
            QuizAttempt.user_id == user_id,
            QuizAttempt.assessment_id == assessment.id,
            QuizAttempt.completed_at.is_not(None),
        )
        .order_by(QuizAttempt.completed_at.desc())
    ).scalars().all()
    best = max((a.accuracy for a in attempts), default=0)
    passed_attempt = next((a for a in attempts if a.passed), None)
    data = {
        "id": assessment.id,
        "slug": assessment.slug,
        "kind": assessment.kind,
        "week_number": assessment.week_number,
        "title": assessment.title,
        "description": assessment.description,
        "duration_minutes": assessment.duration_minutes,
        "pass_threshold": assessment.pass_threshold,
        "question_count": len(assessment.questions),
        "coding_required": bool((assessment.config or {}).get("coding_required", False)),
        "coding_points": 5.0 if assessment.coding_problem else 0.0,
        "attempt_count": len(attempts),
        "best_accuracy": round(best * 100) if attempts else 0,
        "passed": passed_attempt is not None,
        "last_attempt": iso(attempts[0].completed_at) if attempts else None,
        "coding_problem": serialize_problem(assessment.coding_problem) if assessment.coding_problem else None,
        "attempts": [
            {
                "id": attempt.id,
                "score": attempt.score,
                "max_score": attempt.max_score,
                "accuracy": round(attempt.accuracy * 100),
                "passed": attempt.passed,
                "completed_at": iso(attempt.completed_at),
            }
            for attempt in attempts[:5]
        ],
    }
    if detail:
        data["questions"] = [public_question(question) for question in assessment.questions]
        data["coding_problem"] = serialize_problem(assessment.coding_problem) if assessment.coding_problem else None
    return data


def serialize_project(project: Project, progress: ProjectProgress | None) -> dict:
    milestones = project.milestones or []
    done = list(progress.completed_milestones or []) if progress else []
    percent = round(len(done) / len(milestones) * 100) if milestones else 0
    return {
        "id": project.id,
        "slug": project.slug,
        "title": project.title,
        "subtitle": project.subtitle,
        "description": project.description,
        "level": project.level,
        "week_number": project.week_number,
        "skills": project.skills or [],
        "requirements": project.requirements or [],
        "architecture": project.architecture,
        "milestones": milestones,
        "resources": project.resources or [],
        "xp_reward": project.xp_reward,
        "is_capstone": project.is_capstone,
        "progress": {
            "status": progress.status if progress else "not_started",
            "completed_milestones": done,
            "milestone_count": len(milestones),
            "percent": percent,
            "repo_url": progress.repo_url if progress else None,
            "demo_url": progress.demo_url if progress else None,
            "notes": progress.notes if progress else None,
            "score": progress.score if progress else None,
            "feedback": progress.feedback if progress else None,
            "completed_at": iso(progress.completed_at) if progress else None,
        },
    }


def serialize_conversation(conversation: AIMentorConversation, *, include_messages: bool = True) -> dict:
    data = {
        "id": conversation.id,
        "kind": conversation.kind,
        "title": conversation.title,
        "lesson_id": conversation.lesson_id,
        "lesson_day": conversation.lesson.day_number if conversation.lesson else None,
        "context": conversation.context or {},
        "message_count": conversation.message_count,
        "created_at": iso(conversation.created_at),
        "updated_at": iso(conversation.updated_at),
    }
    if include_messages:
        data["messages"] = [serialize_message(message) for message in conversation.messages]
    return data


def serialize_message(message: AIMentorMessage) -> dict:
    return {
        "id": message.id,
        "role": message.role,
        "content": message.content,
        "meta": message.meta or {},
        "created_at": iso(message.created_at),
    }


def attempt_history(db: Session, user_id: int, limit: int = 20) -> list[dict]:
    rows = db.execute(
        select(QuizAttempt)
        .where(QuizAttempt.user_id == user_id, QuizAttempt.completed_at.is_not(None))
        .order_by(QuizAttempt.completed_at.desc())
        .limit(limit)
    ).scalars().all()
    return [
        {
            "id": row.id,
            "kind": row.kind,
            "title": row.title,
            "score": row.score,
            "max_score": row.max_score,
            "accuracy": round(row.accuracy * 100),
            "passed": row.passed,
            "weak_topics": row.weak_topics or [],
            "feedback": row.feedback,
            "completed_at": iso(row.completed_at),
        }
        for row in rows
    ]


def profile_payload(user: User, profile) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "display_name": profile.display_name,
        "target_role": profile.target_role,
        "daily_minutes": profile.daily_minutes,
        "weekly_goal_hours": profile.weekly_goal_hours,
        "timezone": profile.timezone,
        "start_date": iso(profile.start_date),
        "onboarding_completed": profile.onboarding_completed,
        "preferences": profile.preferences or {},
        "xp": profile.xp,
        "streak": profile.streak,
        "longest_streak": profile.longest_streak,
        "level": level_from_xp(profile.xp),
        "created_at": iso(user.created_at),
        "last_login_at": iso(user.last_login_at),
    }


def today_iso() -> str:
    return date.today().isoformat()


def ensure_assessment_question(db: Session, question_id: int) -> AssessmentQuestion:
    question = db.get(AssessmentQuestion, question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Assessment question not found")
    return question


def safe_minutes(seconds: int) -> int:
    return max(0, round(seconds / 60)) if seconds else 0
