"""XP, levels and achievement evaluation."""
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import (
    Achievement,
    CodingSubmission,
    LearningActivity,
    LearningProgress,
    Lesson,
    Module,
    ProjectProgress,
    QuizAttempt,
    SkillMastery,
    User,
    UserAchievement,
)
from ..schemas import level_from_xp
from .progress import completed_days, get_profile, log_activity


def metrics_for(db: Session, user: User) -> dict:
    profile = get_profile(db, user)
    done = completed_days(db, user.id)
    total_lessons = db.execute(select(func.count(Lesson.id)).where(Lesson.is_published.is_(True))).scalar_one()
    problems = db.execute(
        select(func.count(func.distinct(CodingSubmission.problem_id))).where(
            CodingSubmission.user_id == user.id, CodingSubmission.status == "accepted"
        )
    ).scalar_one()
    quizzes = db.execute(
        select(func.count(QuizAttempt.id)).where(
            QuizAttempt.user_id == user.id, QuizAttempt.passed.is_(True), QuizAttempt.completed_at.is_not(None)
        )
    ).scalar_one()
    projects = db.execute(
        select(func.count(ProjectProgress.id)).where(
            ProjectProgress.user_id == user.id, ProjectProgress.status == "completed"
        )
    ).scalar_one()
    debug_sessions = db.execute(
        select(func.count(LearningActivity.id)).where(
            LearningActivity.user_id == user.id, LearningActivity.kind == "debug"
        )
    ).scalar_one()
    skills = {
        row.skill: row.mastery
        for row in db.execute(select(SkillMastery).where(SkillMastery.user_id == user.id)).scalars().all()
    }
    scored_attempts = db.execute(
        select(QuizAttempt).where(
            QuizAttempt.user_id == user.id,
            QuizAttempt.completed_at.is_not(None),
            QuizAttempt.max_score > 0,
        )
    ).scalars().all()
    assessment_average = (
        round(sum(attempt.accuracy for attempt in scored_attempts) / len(scored_attempts) * 100)
        if scored_attempts
        else 0
    )
    week_completion: dict[int, bool] = {}
    modules = db.execute(select(Module).order_by(Module.week_number)).scalars().all()
    for module in modules:
        lesson_ids = [lesson.id for lesson in module.lessons if lesson.is_published]
        if not lesson_ids:
            continue
        completed = db.execute(
            select(func.count(LearningProgress.id)).where(
                LearningProgress.user_id == user.id,
                LearningProgress.lesson_id.in_(lesson_ids),
                LearningProgress.status == "completed",
            )
        ).scalar_one()
        week_completion[module.week_number] = completed == len(lesson_ids)
    return {
        "lessons_completed": len(done),
        "total_lessons": total_lessons,
        "problems_solved": problems,
        "quizzes_passed": quizzes,
        "projects_completed": projects,
        "debug_sessions": debug_sessions,
        "xp": profile.xp,
        "streak": profile.streak,
        "longest_streak": profile.longest_streak,
        "assessment_average": assessment_average,
        "skills": skills,
        "week_completion": week_completion,
        "done_days": done,
        "course_complete": total_lessons > 0 and len(done) >= total_lessons,
    }


def _criteria_progress(criteria: dict, metrics: dict) -> tuple[float, float]:
    kind = criteria.get("type", "metric")
    if kind == "week_complete":
        week = int(criteria.get("week", 1))
        value = 1 if metrics["week_completion"].get(week) else 0
        return value, 1
    if kind == "day_complete":
        day = int(criteria.get("day", 1))
        return (1 if day in metrics["done_days"] else 0), 1
    if kind == "course_complete":
        return (metrics["lessons_completed"] if not metrics["course_complete"] else 1), (metrics["total_lessons"] or 1)
    if kind == "skill":
        skill = criteria.get("skill", "Python")
        target = float(criteria.get("gte", 0.7))
        return round(float(metrics["skills"].get(skill, 0)) * 100, 1), round(target * 100, 1)
    metric = criteria.get("metric", "xp")
    target = float(criteria.get("gte", 1))
    return float(metrics.get(metric, 0)), target


def award_achievements(db: Session, user: User) -> list[UserAchievement]:
    metrics = metrics_for(db, user)
    profile = get_profile(db, user)
    achievements = db.execute(select(Achievement).order_by(Achievement.order_index)).scalars().all()
    owned = {
        row.achievement_id
        for row in db.execute(select(UserAchievement).where(UserAchievement.user_id == user.id)).scalars().all()
    }
    newly: list[UserAchievement] = []
    for achievement in achievements:
        if achievement.id in owned:
            continue
        current, target = _criteria_progress(achievement.criteria or {}, metrics)
        if target > 0 and current >= target:
            ua = UserAchievement(user_id=user.id, achievement_id=achievement.id)
            db.add(ua)
            profile.xp += achievement.xp_reward
            log_activity(
                db,
                user,
                kind="achievement",
                title=f"Achievement unlocked: {achievement.title}",
                detail=achievement.description,
                xp=achievement.xp_reward,
                ref_id=achievement.id,
            )
            newly.append(ua)
    db.flush()
    return newly


def evaluate_achievements(db: Session, user: User) -> list[UserAchievement]:
    award_achievements(db, user)
    return list(
        db.execute(
            select(UserAchievement)
            .where(UserAchievement.user_id == user.id)
            .order_by(UserAchievement.earned_at.desc())
        ).scalars().all()
    )


def achievements_payload(db: Session, user: User) -> dict:
    evaluate_achievements(db, user)
    db.commit()
    metrics = metrics_for(db, user)
    owned = {
        ua.achievement_id: ua
        for ua in db.execute(select(UserAchievement).where(UserAchievement.user_id == user.id)).scalars().all()
    }
    items = []
    for achievement in db.execute(select(Achievement).order_by(Achievement.order_index)).scalars().all():
        current, target = _criteria_progress(achievement.criteria or {}, metrics)
        ua = owned.get(achievement.id)
        items.append(
            {
                "id": achievement.id,
                "slug": achievement.slug,
                "title": achievement.title,
                "description": achievement.description,
                "icon": achievement.icon,
                "tier": achievement.tier,
                "xp_reward": achievement.xp_reward,
                "earned": ua is not None,
                "earned_at": ua.earned_at.isoformat() if ua else None,
                "progress": min(100, round(current / target * 100)) if target else 0,
                "current": current,
                "target": target,
            }
        )
    profile = get_profile(db, user)
    return {
        "items": items,
        "earned_count": sum(1 for i in items if i["earned"]),
        "total": len(items),
        "level": level_from_xp(profile.xp),
    }
