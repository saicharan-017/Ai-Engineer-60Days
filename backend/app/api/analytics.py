from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import (
    CodingSubmission,
    LearningActivity,
    LearningProgress,
    Lesson,
    Module,
    Project,
    ProjectProgress,
    QuestionAttempt,
    QuizAttempt,
    User,
)
from ..schemas import level_from_xp, today_utc
from ..services.progress import (
    activity_series,
    completed_days,
    course_completion,
    current_lesson,
    get_profile,
    refresh_streak,
    skill_snapshot,
    weak_concepts,
    weekly_hours,
)
from .helpers import attempt_history, iso

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("")
def analytics(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_profile(db, user)
    refresh_streak(db, user)
    done = completed_days(db, user.id)
    completion = course_completion(db, user.id)
    active = current_lesson(db, user.id)
    now = today_utc()

    total_seconds = db.execute(
        select(func.sum(LearningProgress.time_spent_seconds)).where(LearningProgress.user_id == user.id)
    ).scalar_one() or 0
    activity_minutes = db.execute(
        select(func.sum(LearningActivity.minutes)).where(LearningActivity.user_id == user.id)
    ).scalar_one() or 0
    questions = db.execute(
        select(QuestionAttempt).where(QuestionAttempt.user_id == user.id)
    ).scalars().all()
    quiz_attempts = db.execute(
        select(QuizAttempt)
        .where(QuizAttempt.user_id == user.id, QuizAttempt.completed_at.is_not(None))
        .order_by(QuizAttempt.completed_at)
    ).scalars().all()
    submissions = db.execute(
        select(CodingSubmission).where(CodingSubmission.user_id == user.id).order_by(CodingSubmission.created_at)
    ).scalars().all()
    projects = db.execute(select(Project).order_by(Project.order_index)).scalars().all()
    project_progress = {
        row.project_id: row
        for row in db.execute(select(ProjectProgress).where(ProjectProgress.user_id == user.id)).scalars().all()
    }

    modules = db.execute(select(Module).order_by(Module.week_number)).scalars().all()
    module_progress = []
    for module in modules:
        lesson_ids = [lesson.id for lesson in module.lessons]
        completed = db.execute(
            select(func.count(LearningProgress.id)).where(
                LearningProgress.user_id == user.id,
                LearningProgress.lesson_id.in_(lesson_ids),
                LearningProgress.status == "completed",
            )
        ).scalar_one() if lesson_ids else 0
        seconds = db.execute(
            select(func.sum(LearningProgress.time_spent_seconds)).where(
                LearningProgress.user_id == user.id,
                LearningProgress.lesson_id.in_(lesson_ids),
            )
        ).scalar_one() if lesson_ids else 0
        module_progress.append(
            {
                "week": module.week_number,
                "title": module.title,
                "completed": int(completed),
                "total": len(lesson_ids),
                "percent": round(completed / len(lesson_ids) * 100) if lesson_ids else 0,
                "minutes": round((seconds or 0) / 60),
            }
        )

    accepted_problems = {row.problem_id for row in submissions if row.status == "accepted"}
    submission_attempts = len(submissions)
    success_rate = round(len(accepted_problems) / max(1, len({row.problem_id for row in submissions})) * 100)
    wrong_attempts = sum(1 for row in submissions if row.status != "accepted")
    runtime_values = [row.runtime_ms for row in submissions if row.runtime_ms]
    graded_quizzes = [row for row in quiz_attempts if row.kind in {"weekly", "mock"}]
    assessment_avg = (
        round(sum(row.accuracy for row in graded_quizzes) / len(graded_quizzes) * 100) if graded_quizzes else 0
    )
    question_accuracy = (
        round(sum(1 for row in questions if row.is_correct) / len(questions) * 100) if questions else 0
    )
    projects_completed = sum(
        1 for project in projects if project_progress.get(project.id) and project_progress[project.id].status == "completed"
    )

    lesson_rows = db.execute(
        select(Lesson.day_number, Lesson.title, Module.week_number, LearningProgress.completed_at, LearningProgress.time_spent_seconds)
        .join(LearningProgress, LearningProgress.lesson_id == Lesson.id)
        .join(Module, Module.id == Lesson.module_id)
        .where(LearningProgress.user_id == user.id, LearningProgress.status == "completed")
        .order_by(LearningProgress.completed_at)
    ).all()
    pace = [
        {
            "day": row[0],
            "title": row[1],
            "week": row[2],
            "completed_at": iso(row[3]),
            "minutes": round((row[4] or 0) / 60),
        }
        for row in lesson_rows
    ]

    categories: dict[str, dict] = {}
    for submission in submissions:
        if not submission.problem:
            continue
        key = submission.problem.category
        bucket = categories.setdefault(key, {"category": key, "attempts": 0, "solved": set()})
        bucket["attempts"] += 1
        if submission.status == "accepted":
            bucket["solved"].add(submission.problem_id)
    category_performance = [
        {
            "category": value["category"],
            "attempts": value["attempts"],
            "solved": len(value["solved"]),
            "success_rate": round(len(value["solved"]) / max(1, value["attempts"]) * 100),
        }
        for value in categories.values()
    ]

    heatmap = []
    start = now - timedelta(days=83)
    minutes_by_date = {
        row[0]: int(row[1] or 0)
        for row in db.execute(
            select(LearningActivity.activity_date, func.sum(LearningActivity.minutes))
            .where(
                LearningActivity.user_id == user.id,
                LearningActivity.activity_date >= start,
                LearningActivity.activity_date <= now,
            )
            .group_by(LearningActivity.activity_date)
        ).all()
    }
    for index in range(84):
        day = start + timedelta(days=index)
        minutes = minutes_by_date.get(day, 0)
        heatmap.append(
            {
                "date": day.isoformat(),
                "weekday": day.weekday(),
                "minutes": minutes,
                "level": 0 if minutes == 0 else 1 if minutes < 30 else 2 if minutes < 60 else 3 if minutes < 120 else 4,
                "is_rest": day.weekday() == 6,
            }
        )

    weekly_series = []
    for index in range(7, -1, -1):
        week_end = now - timedelta(days=index * 7)
        week_start = week_end - timedelta(days=6)
        minutes = db.execute(
            select(func.sum(LearningActivity.minutes)).where(
                LearningActivity.user_id == user.id,
                LearningActivity.activity_date >= week_start,
                LearningActivity.activity_date <= week_end,
            )
        ).scalar_one() or 0
        weekly_series.append(
            {
                "label": f"{week_start.strftime('%d %b')}",
                "start": week_start.isoformat(),
                "end": week_end.isoformat(),
                "hours": round(minutes / 60, 1),
                "goal": profile.weekly_goal_hours,
            }
        )

    attempts_trend = [
        {
            "title": row.title,
            "kind": row.kind,
            "accuracy": round(row.accuracy * 100),
            "passed": row.passed,
            "date": iso(row.completed_at),
        }
        for row in quiz_attempts[-12:]
    ]
    weak = weak_concepts(db, user.id, 5)
    skills = skill_snapshot(db, user.id)
    next_project = next(
        (project for project in projects if not project_progress.get(project.id) or project_progress[project.id].status != "completed"),
        None,
    )
    recommendations = []
    if active:
        recommendations.append(
            {
                "kind": "lesson",
                "title": f"Continue Day {active.day_number}: {active.title}",
                "detail": "The next unlocked study day is ready.",
                "href": f"/lesson/{active.day_number}",
                "priority": "high",
            }
        )
    if weak:
        recommendations.append(
            {
                "kind": "remediation",
                "title": f"Repair {weak[0]['concept']}",
                "detail": weak[0]["recommendation"],
                "href": f"/lesson/{weak[0]['day']}" if weak[0].get("day") else "/curriculum",
                "priority": "high",
            }
        )
    flagged_skill = next((skill for skill in skills if skill["sample_size"] and skill["mastery"] < 40), None)
    if flagged_skill:
        recommendations.append(
            {
                "kind": "skill",
                "title": f"Strengthen {flagged_skill['skill']}",
                "detail": f"Mastery is {flagged_skill['mastery']}%. Targeted practice will raise it fastest.",
                "href": "/arena",
                "priority": "medium",
            }
        )
    next_assessment = next(
        (item for item in attempt_history(db, user.id, 20) if item["kind"] == "weekly" and not item["passed"]),
        None,
    )
    if next_assessment:
        recommendations.append(
            {
                "kind": "assessment",
                "title": f"Retake {next_assessment['title']}",
                "detail": "Review the explanations, then retake. Retakes are unlimited and only XP is awarded once.",
                "href": "/assessments",
                "priority": "medium",
            }
        )
    if next_project:
        recommendations.append(
            {
                "kind": "project",
                "title": f"Make progress on {next_project.title}",
                "detail": next_project.subtitle,
                "href": f"/projects/{next_project.slug}",
                "priority": "medium" if not next_project.is_capstone else "high",
            }
        )
    if profile.streak == 0:
        recommendations.append(
            {
                "kind": "habit",
                "title": "Start a study session today",
                "detail": "Even 20 focused minutes keeps the learning loop alive. Sundays are rest days.",
                "href": "/dashboard",
                "priority": "medium",
            }
        )

    return {
        "overview": {
            "completion_pct": completion,
            "lessons_completed": len(done),
            "total_lessons": 45,
            "current_day": active.day_number if active else 45,
            "learning_hours": round(total_seconds / 3600, 1),
            "activity_hours": round(activity_minutes / 60, 1),
            "question_accuracy": question_accuracy,
            "questions_answered": len(questions),
            "assessment_average": assessment_avg,
            "assessments_taken": len(graded_quizzes),
            "problems_solved": len(accepted_problems),
            "submission_attempts": submission_attempts,
            "submission_success_rate": success_rate,
            "wrong_attempts": wrong_attempts,
            "average_runtime_ms": round(sum(runtime_values) / len(runtime_values)) if runtime_values else 0,
            "projects_completed": projects_completed,
            "total_projects": len(projects),
            "streak": profile.streak,
            "longest_streak": profile.longest_streak,
            "weekly_hours": weekly_hours(db, user.id),
            "weekly_goal_hours": profile.weekly_goal_hours,
            "xp": profile.xp,
            "level": level_from_xp(profile.xp),
        },
        "weekly_series": weekly_series,
        "daily_activity": activity_series(db, user.id, 28),
        "heatmap": heatmap,
        "modules": module_progress,
        "skills": skills,
        "category_performance": category_performance,
        "assessment_trend": attempts_trend,
        "assessment_history": attempt_history(db, user.id, 12),
        "pace": pace,
        "weak_areas": weak,
        "recommendations": recommendations,
        "insights": _insights(profile, completion, question_accuracy, assessment_avg, weak, len(accepted_problems)),
        "generated_at": iso(now),
    }


def _insights(profile, completion, question_accuracy, assessment_avg, weak, solved) -> list[dict]:
    out = []
    if completion >= 50:
        out.append({"tone": "positive", "text": f"You are past halfway: {completion}% of the course is complete."})
    if profile.streak >= 3:
        out.append({"tone": "positive", "text": f"A {profile.streak}-day streak means consistency is becoming a habit."})
    if question_accuracy and question_accuracy < 70:
        out.append({"tone": "focus", "text": f"Your understanding-check accuracy is {question_accuracy}%. Review explanations before moving on."})
    if assessment_avg and assessment_avg < 75:
        out.append({"tone": "focus", "text": f"Weekly mastery is averaging {assessment_avg}%, below the 75% threshold. Use the retake loop deliberately."})
    if weak:
        out.append({"tone": "focus", "text": f"Your most repeated mistake is {weak[0]['concept']} ({weak[0]['mistakes']} misses)."})
    if solved >= 10:
        out.append({"tone": "positive", "text": f"{solved} coding problems solved — enough evidence to start talking about them in interviews."})
    if not out:
        out.append({"tone": "neutral", "text": "Complete a lesson and an understanding check to start generating personalised insights."})
    return out
