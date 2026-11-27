"""Progress, mastery, streak and activity services."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import (
    AIMentorConversation,
    Assessment,
    CodingProblem,
    CodingSubmission,
    LearningActivity,
    LearningProgress,
    Lesson,
    LessonQuestion,
    Module,
    Project,
    ProjectProgress,
    QuestionAttempt,
    QuizAttempt,
    SkillMastery,
    User,
    UserAchievement,
    UserProfile,
    utcnow,
)
from ..schemas import level_from_xp, today_utc, week_number_for_day

SKILLS = [
    "Python",
    "DSA",
    "SQL",
    "Backend",
    "Machine Learning",
    "LLMs",
    "Embeddings",
    "RAG",
    "AI Agents",
]

SKILL_LESSON_RANGE = {
    "Python": (1, 18),
    "DSA": (25, 30),
    "SQL": (23, 25),
    "Backend": (27, 36),
    "Machine Learning": (37, 38),
    "LLMs": (39, 41),
    "Embeddings": (42, 42),
    "RAG": (44, 44),
    "AI Agents": (45, 45),
}

SKILL_ALIASES = {
    "ai": "Machine Learning",
    "ml": "Machine Learning",
    "machine learning": "Machine Learning",
    "llm": "LLMs",
    "llms": "LLMs",
    "genai": "LLMs",
    "prompting": "LLMs",
    "agents": "AI Agents",
    "ai agents": "AI Agents",
    "backend": "Backend",
    "fastapi": "Backend",
    "http": "Backend",
    "security": "Backend",
    "testing": "Backend",
    "sqlalchemy": "SQL",
    "sql": "SQL",
    "dsa": "DSA",
    "python": "Python",
    "embeddings": "Embeddings",
    "rag": "RAG",
}


def canonical_skill(skill: str | None) -> str:
    key = (skill or "Python").strip().lower()
    return SKILL_ALIASES.get(key, skill or "Python")


def get_profile(db: Session, user: User) -> UserProfile:
    profile = user.profile
    if profile is None:
        profile = UserProfile(user_id=user.id, display_name=user.email.split("@")[0].title())
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


def completed_days(db: Session, user_id: int) -> set[int]:
    rows = db.execute(
        select(Lesson.day_number)
        .join(LearningProgress, LearningProgress.lesson_id == Lesson.id)
        .where(LearningProgress.user_id == user_id, LearningProgress.status == "completed")
    ).scalars().all()
    return set(rows)


def current_lesson(db: Session, user_id: int) -> Lesson | None:
    done = completed_days(db, user_id)
    lessons = db.execute(select(Lesson).where(Lesson.is_published.is_(True)).order_by(Lesson.day_number)).scalars().all()
    for lesson in lessons:
        if lesson.day_number not in done:
            return lesson
    return lessons[-1] if lessons else None


def unlocked_through(db: Session, user_id: int) -> int:
    done = completed_days(db, user_id)
    if not done:
        return 1
    # Allow the next lesson after the furthest completed day.
    return min(45, max(done) + 1)


def lesson_unlocked(db: Session, user_id: int, day: int) -> bool:
    return day <= unlocked_through(db, user_id)


def lesson_status(db: Session, user_id: int, lesson: Lesson) -> str:
    progress = db.execute(
        select(LearningProgress).where(
            LearningProgress.user_id == user_id, LearningProgress.lesson_id == lesson.id
        )
    ).scalar_one_or_none()
    if progress and progress.status == "completed":
        return "completed"
    if not lesson_unlocked(db, user_id, lesson.day_number):
        return "locked"
    if progress:
        return "in_progress"
    return "available"


def record_study_seconds(db: Session, user: User, seconds: int) -> None:
    if seconds <= 0:
        return
    today = today_utc()
    activity = db.execute(
        select(LearningActivity).where(
            LearningActivity.user_id == user.id,
            LearningActivity.kind == "study",
            LearningActivity.activity_date == today,
        )
    ).scalars().first()
    if activity:
        meta = dict(activity.meta or {})
        meta["seconds"] = int(meta.get("seconds", activity.minutes * 60)) + seconds
        activity.meta = meta
        activity.minutes = max(0, round(meta["seconds"] / 60))
        activity.occurred_at = utcnow()
    else:
        db.add(
            LearningActivity(
                user_id=user.id,
                kind="study",
                title="Study session",
                minutes=max(0, round(seconds / 60)),
                activity_date=today,
                meta={"seconds": seconds},
            )
        )
    db.flush()


def log_activity(
    db: Session,
    user: User,
    *,
    kind: str,
    title: str,
    detail: str = "",
    minutes: int = 0,
    xp: int = 0,
    ref_id: int | None = None,
    accuracy: float | None = None,
    meta: dict[str, Any] | None = None,
    activity_date: date | None = None,
) -> LearningActivity:
    activity = LearningActivity(
        user_id=user.id,
        kind=kind,
        ref_id=ref_id,
        title=title,
        detail=detail,
        minutes=minutes,
        xp=xp,
        accuracy=accuracy,
        meta=meta or {},
        activity_date=activity_date or today_utc(),
    )
    db.add(activity)
    db.flush()
    return activity


def xp_already_awarded(db: Session, user_id: int, kind: str, ref_id: int | None) -> bool:
    if ref_id is None:
        return False
    stmt = select(func.count(LearningActivity.id)).where(
        LearningActivity.user_id == user_id,
        LearningActivity.kind == kind,
        LearningActivity.ref_id == ref_id,
        LearningActivity.xp > 0,
    )
    return bool(db.execute(stmt).scalar_one())


def award_xp(
    db: Session,
    user: User,
    amount: int,
    *,
    kind: str,
    title: str,
    ref_id: int | None = None,
    detail: str = "",
    once: bool = True,
    minutes: int = 0,
    accuracy: float | None = None,
    meta: dict[str, Any] | None = None,
) -> int:
    if amount <= 0:
        return 0
    if once and xp_already_awarded(db, user.id, kind, ref_id):
        return 0
    profile = get_profile(db, user)
    profile.xp = max(0, profile.xp + amount)
    profile.last_active_date = today_utc()
    log_activity(
        db,
        user,
        kind=kind,
        title=title,
        detail=detail,
        xp=amount,
        minutes=minutes,
        ref_id=ref_id,
        accuracy=accuracy,
        meta=meta,
    )
    db.flush()
    return amount


def update_mastery(db: Session, user: User, skill: str, correct: bool, concept: str = "") -> SkillMastery:
    skill = canonical_skill(skill)
    row = db.execute(
        select(SkillMastery).where(SkillMastery.user_id == user.id, SkillMastery.skill == skill)
    ).scalar_one_or_none()
    if row is None:
        row = SkillMastery(user_id=user.id, skill=skill, mastery=0.0, attempts=0, correct=0, evidence={})
        db.add(row)
    prior = row.mastery if row.attempts else 0.5
    target = 1.0 if correct else 0.0
    row.mastery = round(max(0.0, min(1.0, prior * 0.68 + target * 0.32)), 4)
    row.attempts += 1
    row.correct += 1 if correct else 0
    evidence = dict(row.evidence or {})
    if concept:
        bucket = evidence.setdefault(concept, {"attempts": 0, "correct": 0})
        bucket["attempts"] += 1
        bucket["correct"] += 1 if correct else 0
    evidence["last_result"] = "correct" if correct else "incorrect"
    row.evidence = evidence
    db.flush()
    return row


def ensure_skill_rows(db: Session, user_id: int) -> list[SkillMastery]:
    existing = {
        row.skill: row
        for row in db.execute(select(SkillMastery).where(SkillMastery.user_id == user_id)).scalars().all()
    }
    for skill in SKILLS:
        if skill not in existing:
            row = SkillMastery(user_id=user_id, skill=skill, mastery=0.0, attempts=0, correct=0, evidence={})
            db.add(row)
            existing[skill] = row
    db.commit()
    return [existing[s] for s in SKILLS]


def _streak_dates(dates: set[date], today: date) -> int:
    """Count consecutive study days, skipping Sundays entirely."""
    if not dates:
        return 0
    cursor = today
    if cursor not in dates:
        cursor -= timedelta(days=1)
    # If yesterday was Sunday and nothing happened, skip back to Saturday.
    streak = 0
    guard = 0
    while guard < 400:
        guard += 1
        if cursor.weekday() == 6:  # Sunday: rest, does not break the streak
            cursor -= timedelta(days=1)
            continue
        if cursor in dates:
            streak += 1
            cursor -= timedelta(days=1)
            continue
        break
    return streak


def refresh_streak(db: Session, user: User) -> int:
    profile = get_profile(db, user)
    dates = set(
        db.execute(
            select(LearningActivity.activity_date).where(LearningActivity.user_id == user.id).distinct()
        ).scalars().all()
    )
    # Completing a lesson counts as activity even if no heartbeat was recorded.
    dates.update(
        db.execute(
            select(func.date(LearningProgress.completed_at))
            .where(LearningProgress.user_id == user.id, LearningProgress.completed_at.is_not(None))
        ).scalars().all()
    )
    cleaned: set[date] = set()
    for d in dates:
        if isinstance(d, datetime):
            cleaned.add(d.date())
        elif isinstance(d, date):
            cleaned.add(d)
        elif isinstance(d, str):
            try:
                cleaned.add(date.fromisoformat(d))
            except ValueError:
                pass
    streak = _streak_dates(cleaned, today_utc())
    profile.streak = streak
    profile.longest_streak = max(profile.longest_streak or 0, streak)
    if cleaned:
        profile.last_active_date = max(cleaned)
    db.flush()
    return streak


def weekly_hours(db: Session, user_id: int, reference: date | None = None) -> float:
    reference = reference or today_utc()
    start = reference - timedelta(days=reference.weekday())
    rows = db.execute(
        select(LearningActivity.minutes).where(
            LearningActivity.user_id == user_id,
            LearningActivity.activity_date >= start,
            LearningActivity.activity_date <= reference,
        )
    ).scalars().all()
    return round(sum(rows or []) / 60, 1)


def activity_series(db: Session, user_id: int, days: int = 14) -> list[dict]:
    end = today_utc()
    start = end - timedelta(days=days - 1)
    rows = db.execute(
        select(LearningActivity.activity_date, func.sum(LearningActivity.minutes), func.sum(LearningActivity.xp))
        .where(
            LearningActivity.user_id == user_id,
            LearningActivity.activity_date >= start,
            LearningActivity.activity_date <= end,
        )
        .group_by(LearningActivity.activity_date)
    ).all()
    by_date = {r[0]: {"minutes": int(r[1] or 0), "xp": int(r[2] or 0)} for r in rows}
    out = []
    for i in range(days):
        d = start + timedelta(days=i)
        item = by_date.get(d, {"minutes": 0, "xp": 0})
        out.append(
            {
                "date": d.isoformat(),
                "weekday": d.strftime("%a"),
                "minutes": item["minutes"],
                "hours": round(item["minutes"] / 60, 1),
                "xp": item["xp"],
                "is_rest": d.weekday() == 6,
            }
        )
    return out


def weak_concepts(db: Session, user_id: int, limit: int = 5) -> list[dict]:
    rows = db.execute(
        select(
            QuestionAttempt.concept,
            func.count(QuestionAttempt.id),
            func.max(QuestionAttempt.created_at),
        )
        .where(QuestionAttempt.user_id == user_id, QuestionAttempt.is_correct.is_(False))
        .group_by(QuestionAttempt.concept)
        .order_by(func.count(QuestionAttempt.id).desc())
        .limit(limit)
    ).all()
    results = []
    for concept, count, _last in rows:
        if not concept:
            continue
        lesson = db.execute(
            select(Lesson)
            .join(LessonQuestion, LessonQuestion.lesson_id == Lesson.id)
            .where(LessonQuestion.concept == concept)
            .order_by(Lesson.day_number)
        ).scalars().first()
        results.append(
            {
                "concept": concept,
                "mistakes": int(count),
                "day": lesson.day_number if lesson else None,
                "lesson_title": lesson.title if lesson else None,
                "recommendation": (
                    f"Revisit Day {lesson.day_number}: {lesson.title}" if lesson else "Generate targeted practice"
                ),
            }
        )
    return results


def skill_snapshot(db: Session, user_id: int) -> list[dict]:
    rows = {r.skill: r for r in db.execute(select(SkillMastery).where(SkillMastery.user_id == user_id)).scalars().all()}
    out = []
    for skill in SKILLS:
        row = rows.get(skill)
        mastery = round((row.mastery if row else 0.0) * 100)
        out.append(
            {
                "skill": skill,
                "mastery": mastery,
                "attempts": row.attempts if row else 0,
                "correct": row.correct if row else 0,
                "status": "strong" if mastery >= 75 else "developing" if mastery >= 40 else "needs_work",
                "sample_size": row.attempts if row else 0,
            }
        )
    return out


def check_lesson_completion_ready(db: Session, user_id: int, lesson_id: int) -> tuple[bool, str]:
    total_questions = db.execute(
        select(func.count(LessonQuestion.id)).where(LessonQuestion.lesson_id == lesson_id)
    ).scalar_one()
    attempted = db.execute(
        select(func.count(func.distinct(QuestionAttempt.question_id))).where(
            QuestionAttempt.user_id == user_id,
            QuestionAttempt.lesson_id == lesson_id,
            QuestionAttempt.context == "lesson",
        )
    ).scalar_one()
    required = min(3, total_questions)
    if attempted < required:
        return False, f"Answer at least {required} understanding checks before completing this lesson ({attempted}/{required} done)."
    return True, ""


def course_completion(db: Session, user_id: int) -> int:
    total = db.execute(select(func.count(Lesson.id)).where(Lesson.is_published.is_(True))).scalar_one()
    done = db.execute(
        select(func.count(LearningProgress.id)).where(
            LearningProgress.user_id == user_id, LearningProgress.status == "completed"
        )
    ).scalar_one()
    return round(done / total * 100) if total else 0


def dashboard_payload(db: Session, user: User) -> dict:
    from ..services.gamification import evaluate_achievements

    profile = get_profile(db, user)
    ensure_skill_rows(db, user.id)
    lessons = db.execute(select(Lesson).where(Lesson.is_published.is_(True)).order_by(Lesson.day_number)).scalars().all()
    done = completed_days(db, user.id)
    active = current_lesson(db, user.id)
    total_time = db.execute(
        select(func.sum(LearningProgress.time_spent_seconds)).where(LearningProgress.user_id == user.id)
    ).scalar_one() or 0
    problems_solved = db.execute(
        select(func.count(func.distinct(CodingSubmission.problem_id))).where(
            CodingSubmission.user_id == user.id, CodingSubmission.status == "accepted"
        )
    ).scalar_one()
    attempts = db.execute(
        select(QuizAttempt)
        .where(QuizAttempt.user_id == user.id, QuizAttempt.completed_at.is_not(None))
        .order_by(QuizAttempt.completed_at.desc())
    ).scalars().all()
    scored = [a for a in attempts if a.max_score > 0]
    assessment_avg = round(sum(a.accuracy for a in scored) / len(scored) * 100) if scored else 0
    refresh_streak(db, user)
    db.commit()

    progress = None
    if active:
        progress = db.execute(
            select(LearningProgress).where(
                LearningProgress.user_id == user.id, LearningProgress.lesson_id == active.id
            )
        ).scalar_one_or_none()
    today = today_utc()
    day_number = active.day_number if active else 45
    daily_attempt = db.execute(
        select(QuizAttempt)
        .where(
            QuizAttempt.user_id == user.id,
            QuizAttempt.kind == "daily",
            QuizAttempt.lesson_id == (active.id if active else -1),
            QuizAttempt.completed_at.is_not(None),
        )
        .order_by(QuizAttempt.completed_at.desc())
    ).scalars().first()
    coding_solved_today = db.execute(
        select(func.count(CodingSubmission.id)).where(
            CodingSubmission.user_id == user.id,
            CodingSubmission.status == "accepted",
            func.date(CodingSubmission.created_at) == today,
        )
    ).scalar_one()
    week = week_number_for_day(day_number)

    activities = db.execute(
        select(LearningActivity)
        .where(LearningActivity.user_id == user.id)
        .order_by(LearningActivity.occurred_at.desc())
        .limit(10)
    ).scalars().all()

    weekly = weekly_hours(db, user.id)
    earned = evaluate_achievements(db, user)
    db.commit()

    lesson_payload = None
    if active:
        module = db.get(Module, active.module_id)
        lesson_payload = {
            "id": active.id,
            "day": active.day_number,
            "week": module.week_number if module else week,
            "title": active.title,
            "summary": active.summary,
            "goal": active.goal,
            "objectives": active.objectives,
            "skills": active.skills,
            "estimated_minutes": active.estimated_minutes,
            "study_date": active.study_date.isoformat(),
            "progress_pct": progress.progress_pct if progress else 0,
            "status": lesson_status(db, user.id, active),
        }

    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "display_name": profile.display_name,
            "target_role": profile.target_role,
            "joined_at": user.created_at.isoformat(),
        },
        "level": level_from_xp(profile.xp),
        "course": {
            "start_date": lessons[0].module.course.start_date.isoformat() if lessons else "2026-12-10",
            "end_date": lessons[0].module.course.end_date.isoformat() if lessons else "2027-01-30",
            "total_days": len(lessons),
            "days_completed": len(done),
            "completion_pct": course_completion(db, user.id),
            "current_day": day_number,
            "current_week": week,
            "today": today.isoformat(),
            "is_rest_day": today.weekday() == 6,
        },
        "metrics": {
            "completion_pct": course_completion(db, user.id),
            "learning_hours": round(total_time / 3600, 1),
            "lessons_completed": len(done),
            "problems_solved": problems_solved,
            "assessment_average": assessment_avg,
            "streak": profile.streak,
            "longest_streak": profile.longest_streak,
            "xp": profile.xp,
            "weekly_hours": weekly,
            "weekly_goal_hours": profile.weekly_goal_hours,
            "weekly_goal_pct": min(100, round(weekly / profile.weekly_goal_hours * 100)) if profile.weekly_goal_hours else 0,
            "coding_solved_today": coding_solved_today,
        },
        "continue_learning": lesson_payload,
        "today_mission": {
            "day": day_number,
            "week": week,
            "lesson": lesson_payload,
            "practice_done": coding_solved_today > 0,
            "daily_check_passed": bool(daily_attempt and daily_attempt.passed),
            "daily_check_attempted": bool(daily_attempt),
            "objectives": active.objectives if active else [],
            "estimated_minutes": active.estimated_minutes if active else 0,
        },
        "skills": skill_snapshot(db, user.id),
        "weak_areas": weak_concepts(db, user.id),
        "recent_activity": [
            {
                "id": a.id,
                "kind": a.kind,
                "title": a.title,
                "detail": a.detail,
                "xp": a.xp,
                "minutes": a.minutes,
                "accuracy": a.accuracy,
                "occurred_at": a.occurred_at.isoformat(),
                "date": a.activity_date.isoformat(),
            }
            for a in activities
        ],
        "activity": activity_series(db, user.id, 14),
        "assessment_history": [
            {
                "id": a.id,
                "title": a.title,
                "kind": a.kind,
                "accuracy": round(a.accuracy * 100),
                "passed": a.passed,
                "date": a.completed_at.isoformat() if a.completed_at else None,
            }
            for a in attempts[:8]
        ],
        "achievements": [
            {
                "slug": ua.achievement.slug,
                "title": ua.achievement.title,
                "icon": ua.achievement.icon,
                "tier": ua.achievement.tier,
                "earned_at": ua.earned_at.isoformat(),
            }
            for ua in earned
        ],
        "streak_calendar": activity_series(db, user.id, 28),
    }
