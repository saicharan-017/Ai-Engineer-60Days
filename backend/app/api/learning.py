from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import (
    Assessment,
    Course,
    LearningActivity,
    LearningProgress,
    Lesson,
    LessonQuestion,
    Module,
    QuestionAttempt,
    QuizAttempt,
    User,
    utcnow,
)
from ..schemas import AnswerRequest, DailySubmitRequest, HeartbeatRequest
from ..services.gamification import evaluate_achievements
from ..services.grading import grade_answer, public_question, reveal_question
from ..services.progress import (
    award_xp,
    canonical_skill,
    check_lesson_completion_ready,
    completed_days,
    current_lesson,
    get_profile,
    lesson_status,
    lesson_unlocked,
    log_activity,
    refresh_streak,
    update_mastery,
)
from .helpers import (
    get_lesson,
    iso,
    lesson_module_week,
    progress_for,
    serialize_lesson,
    serialize_section,
)

router = APIRouter(tags=["curriculum"])


@router.get("/curriculum")
def curriculum(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    course = db.execute(select(Course).where(Course.slug == "ai-engineer-60")).scalar_one_or_none()
    if not course:
        raise HTTPException(status_code=503, detail="The curriculum has not been seeded yet")
    modules = db.execute(
        select(Module).where(Module.course_id == course.id).order_by(Module.week_number)
    ).scalars().all()
    done = completed_days(db, user.id)
    active = current_lesson(db, user.id)
    assessments = {
        assessment.week_number: assessment
        for assessment in db.execute(select(Assessment).where(Assessment.kind == "weekly")).scalars().all()
    }
    weeks = []
    for module in modules:
        lessons = sorted(module.lessons, key=lambda lesson: lesson.day_number)
        completed = sum(1 for lesson in lessons if lesson.day_number in done)
        exam = assessments.get(module.week_number)
        weeks.append(
            {
                "week": module.week_number,
                "title": module.title,
                "summary": module.summary,
                "objectives": module.objectives or [],
                "lesson_count": len(lessons),
                "completed_count": completed,
                "progress_pct": round(completed / len(lessons) * 100) if lessons else 0,
                "date_range": {
                    "start": iso(lessons[0].study_date) if lessons else None,
                    "end": iso(lessons[-1].study_date) if lessons else None,
                },
                "assessment": (
                    {
                        "id": exam.id,
                        "slug": exam.slug,
                        "title": exam.title,
                        "duration_minutes": exam.duration_minutes,
                        "question_count": len(exam.questions),
                    }
                    if exam
                    else None
                ),
                "lessons": [
                    {
                        **serialize_lesson(db, user, lesson),
                        "is_current": bool(active and active.id == lesson.id),
                    }
                    for lesson in lessons
                ],
            }
        )
    return {
        "course": {
            "id": course.id,
            "slug": course.slug,
            "title": course.title,
            "description": course.description,
            "start_date": iso(course.start_date),
            "end_date": iso(course.end_date),
            "total_days": course.total_days,
            "planned_hours": course.planned_hours,
            "days_completed": len(done),
            "current_day": active.day_number if active else course.total_days,
        },
        "weeks": weeks,
        "total_lessons": sum(len(module.lessons) for module in modules),
        "total_completed": len(done),
    }


@router.get("/lessons/{day}")
def lesson_detail(day: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    lesson = get_lesson(db, day)
    if not lesson.is_published and user.role != "admin":
        raise HTTPException(status_code=404, detail="This lesson is not published")
    if user.role != "admin" and not lesson_unlocked(db, user.id, day):
        raise HTTPException(
            status_code=403,
            detail="This lesson is locked. Complete the previous study day to unlock it.",
        )
    progress = progress_for(db, user.id, lesson.id)
    if progress is None:
        progress = LearningProgress(
            user_id=user.id,
            lesson_id=lesson.id,
            status="in_progress",
            progress_pct=1,
            last_section=(lesson.sections[0].kind if lesson.sections else None),
        )
        db.add(progress)
        db.commit()
        db.refresh(progress)
    attempts = db.execute(
        select(QuestionAttempt)
        .where(QuestionAttempt.user_id == user.id, QuestionAttempt.lesson_id == lesson.id)
        .order_by(QuestionAttempt.created_at.desc())
    ).scalars().all()
    attempted_ids = {a.question_id for a in attempts}
    latest_by_question = {}
    for attempt in attempts:
        latest_by_question.setdefault(attempt.question_id, attempt)
    daily = db.execute(
        select(QuizAttempt)
        .where(
            QuizAttempt.user_id == user.id,
            QuizAttempt.lesson_id == lesson.id,
            QuizAttempt.kind == "daily",
            QuizAttempt.completed_at.is_not(None),
        )
        .order_by(QuizAttempt.completed_at.desc())
    ).scalars().first()
    data = serialize_lesson(db, user, lesson, include_sections=True, include_questions=True)
    data["progress"] = {
        "status": progress.status,
        "progress_pct": progress.progress_pct,
        "time_spent_seconds": progress.time_spent_seconds,
        "last_section": progress.last_section,
        "started_at": iso(progress.started_at),
        "completed_at": iso(progress.completed_at),
    }
    data["question_activity"] = [
        {
            "question_id": question_id,
            "answered": True,
            "correct": latest_by_question[question_id].is_correct,
            "attempts": sum(1 for a in attempts if a.question_id == question_id),
        }
        for question_id in attempted_ids
    ]
    data["daily_check"] = (
        {
            "id": daily.id,
            "score": daily.score,
            "max_score": daily.max_score,
            "accuracy": round(daily.accuracy * 100),
            "passed": daily.passed,
            "completed_at": iso(daily.completed_at),
            "feedback": daily.feedback,
            "weak_topics": daily.weak_topics or [],
        }
        if daily
        else None
    )
    next_lesson = db.execute(
        select(Lesson).where(Lesson.day_number == day + 1, Lesson.is_published.is_(True))
    ).scalar_one_or_none()
    previous_lesson = db.execute(
        select(Lesson).where(Lesson.day_number == day - 1, Lesson.is_published.is_(True))
    ).scalar_one_or_none()
    data["navigation"] = {
        "previous": previous_lesson.day_number if previous_lesson else None,
        "next": next_lesson.day_number if next_lesson else None,
        "next_unlocked": lesson_unlocked(db, user.id, day + 1) if day < 45 else False,
    }
    return data


@router.post("/lessons/{day}/start")
def start_lesson(day: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    lesson = get_lesson(db, day)
    if user.role != "admin" and not lesson_unlocked(db, user.id, day):
        raise HTTPException(status_code=403, detail="Complete the previous study day first")
    progress = progress_for(db, user.id, lesson.id)
    if not progress:
        progress = LearningProgress(
            user_id=user.id,
            lesson_id=lesson.id,
            status="in_progress",
            progress_pct=1,
            last_section=(lesson.sections[0].kind if lesson.sections else None),
        )
        db.add(progress)
    elif progress.status != "completed":
        progress.status = "in_progress"
        progress.last_viewed_at = utcnow()
        progress.progress_pct = max(1, progress.progress_pct)
    db.commit()
    return serialize_lesson(db, user, lesson)


@router.post("/lessons/{day}/heartbeat")
def heartbeat(
    day: int,
    payload: HeartbeatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lesson = get_lesson(db, day)
    progress = progress_for(db, user.id, lesson.id)
    if progress is None:
        progress = LearningProgress(user_id=user.id, lesson_id=lesson.id, status="in_progress", progress_pct=1)
        db.add(progress)
    if progress.status != "completed":
        progress.status = "in_progress"
    progress.time_spent_seconds = max(0, (progress.time_spent_seconds or 0) + payload.seconds)
    progress.last_viewed_at = utcnow()
    if payload.section:
        progress.last_section = payload.section
    if payload.progress_pct is not None:
        progress.progress_pct = max(progress.progress_pct or 0, payload.progress_pct)
    # Heartbeats should not inflate dashboard activity; they are tracked on the lesson row.
    db.commit()
    return {
        "ok": True,
        "time_spent_seconds": progress.time_spent_seconds,
        "progress_pct": progress.progress_pct,
        "status": progress.status,
    }


@router.post("/lessons/{day}/answers")
def answer_question(
    day: int,
    payload: AnswerRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lesson = get_lesson(db, day)
    question = db.get(LessonQuestion, payload.question_id)
    if not question or question.lesson_id != lesson.id:
        raise HTTPException(status_code=404, detail="That question does not belong to this lesson")
    correct = grade_answer(question.kind, question.options or [], question.answer or {}, payload.answer)
    attempt = QuestionAttempt(
        user_id=user.id,
        question_id=question.id,
        lesson_id=lesson.id,
        context=payload.context[:30] if payload.context else "lesson",
        answer=payload.answer if isinstance(payload.answer, (dict, list, str, int, float)) else {"value": str(payload.answer)},
        is_correct=correct,
        concept=question.concept,
    )
    db.add(attempt)
    update_mastery(db, user, question.skill, correct, question.concept)
    xp = 0
    if correct:
        xp = award_xp(
            db,
            user,
            8,
            kind="question",
            title=f"Correct check: {question.concept}",
            ref_id=question.id,
            detail=f"Day {day} understanding check",
            once=True,
        )
    progress = progress_for(db, user.id, lesson.id)
    if progress and progress.status != "completed":
        progress.last_viewed_at = utcnow()
        progress.progress_pct = max(progress.progress_pct or 0, 10)
    db.commit()
    reveal = reveal_question(question)
    return {
        "correct": correct,
        "xp_awarded": xp,
        "feedback": (
            f"Correct. {question.explanation}"
            if correct
            else f"Not yet. {question.misconception or 'Re-read the section that introduced this idea.'} {question.explanation}"
        ),
        "explanation": question.explanation,
        "misconception": question.misconception,
        "correct_index": reveal.get("correct_index"),
        "accepted_answer": reveal.get("accepted_answer"),
        "correct_order": reveal.get("correct_order"),
        "sample_solution": reveal.get("sample_solution"),
        "concept": question.concept,
        "skill": canonical_skill(question.skill),
        "mastery_delta": "up" if correct else "needs_work",
    }


@router.post("/lessons/{day}/submit")
def submit_daily_check(
    day: int,
    payload: DailySubmitRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lesson = get_lesson(db, day)
    if user.role != "admin" and not lesson_unlocked(db, user.id, day):
        raise HTTPException(status_code=403, detail="Complete the previous study day first")
    questions = {question.id: question for question in lesson.questions}
    submitted: dict[int, dict] = {}
    for item in payload.answers:
        try:
            question_id = int(item.get("question_id"))
        except (TypeError, ValueError, AttributeError):
            continue
        if question_id in questions:
            submitted[question_id] = item
    if not submitted:
        raise HTTPException(status_code=422, detail="Submit at least one answer for this lesson")

    graded = []
    score = 0.0
    weak_topics = []
    for question in lesson.questions:
        if question.id not in submitted:
            graded.append(
                {
                    "question_id": question.id,
                    "answered": False,
                    "correct": False,
                    "concept": question.concept,
                    "explanation": question.explanation,
                    "misconception": question.misconception,
                    "correct_index": (question.answer or {}).get("index"),
                    "accepted_answer": (question.answer or {}).get("accept"),
                }
            )
            weak_topics.append(question.concept)
            continue
        raw = submitted[question.id].get("answer")
        correct = grade_answer(question.kind, question.options or [], question.answer or {}, raw)
        score += 1 if correct else 0
        if not correct:
            weak_topics.append(question.concept)
        db.add(
            QuestionAttempt(
                user_id=user.id,
                question_id=question.id,
                lesson_id=lesson.id,
                context="daily",
                answer=raw if isinstance(raw, (dict, list, str, int, float)) else {"value": str(raw)},
                is_correct=correct,
                concept=question.concept,
            )
        )
        update_mastery(db, user, question.skill, correct, question.concept)
        graded.append(
            {
                "question_id": question.id,
                "answered": True,
                "correct": correct,
                "concept": question.concept,
                "explanation": question.explanation,
                "misconception": question.misconception,
                "correct_index": (question.answer or {}).get("index"),
                "accepted_answer": (question.answer or {}).get("accept") or (question.answer or {}).get("text"),
                "correct_order": (question.answer or {}).get("order"),
            }
        )

    total = len(lesson.questions)
    accuracy = round(score / total, 4) if total else 0
    passed = accuracy >= 0.75
    feedback = (
        f"Passed with {score:g}/{total}. "
        + ("Your reasoning is solid; move to the practice lab to apply it." if passed else "Review the explanations, then retake this check. Mastery needs 75%.")
        + (f" Focus next on: {', '.join(weak_topics[:3])}." if weak_topics else "")
    )
    attempt = QuizAttempt(
        user_id=user.id,
        lesson_id=lesson.id,
        kind="daily",
        title=f"Day {day} knowledge check",
        score=score,
        max_score=total,
        accuracy=accuracy,
        passed=passed,
        answers=graded,
        weak_topics=weak_topics,
        feedback=feedback,
        time_taken_seconds=payload.time_taken_seconds,
        completed_at=utcnow(),
    )
    db.add(attempt)
    db.flush()
    xp = 0
    if passed:
        xp = award_xp(
            db,
            user,
            40,
            kind="daily_check",
            title=f"Day {day} knowledge check passed",
            ref_id=lesson.id,
            detail=f"{score:g}/{total} correct",
            once=True,
            accuracy=accuracy,
            minutes=max(1, payload.time_taken_seconds // 60),
        )
    db.commit()
    return {
        "attempt_id": attempt.id,
        "score": score,
        "max_score": total,
        "accuracy": round(accuracy * 100),
        "passed": passed,
        "xp_awarded": xp,
        "feedback": feedback,
        "weak_topics": weak_topics,
        "questions": graded,
        "next_step": "practice" if passed else "review",
    }


@router.post("/lessons/{day}/complete")
def complete_lesson(day: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    lesson = get_lesson(db, day)
    if user.role != "admin" and not lesson_unlocked(db, user.id, day):
        raise HTTPException(status_code=403, detail="Complete the previous study day first")
    progress = progress_for(db, user.id, lesson.id)
    if not progress:
        raise HTTPException(status_code=400, detail="Open and study the lesson before marking it complete")
    ready, reason = check_lesson_completion_ready(db, user.id, lesson.id)
    if not ready:
        raise HTTPException(status_code=400, detail=reason)
    already = progress.status == "completed"
    progress.status = "completed"
    progress.progress_pct = 100
    progress.completed_at = progress.completed_at or utcnow()
    progress.last_viewed_at = utcnow()
    xp = award_xp(
        db,
        user,
        80,
        kind="lesson",
        title=f"Completed Day {day}: {lesson.title}",
        ref_id=lesson.id,
        detail="Studied every section and passed the understanding checks.",
        once=True,
        minutes=max(1, (progress.time_spent_seconds or 0) // 60),
    )
    refresh_streak(db, user)
    newly = evaluate_achievements(db, user)
    db.commit()
    next_lesson = db.execute(
        select(Lesson).where(Lesson.day_number == day + 1, Lesson.is_published.is_(True))
    ).scalar_one_or_none()
    return {
        "ok": True,
        "already_completed": already,
        "xp_awarded": xp,
        "lesson": serialize_lesson(db, user, lesson),
        "next_day": next_lesson.day_number if next_lesson else None,
        "next_title": next_lesson.title if next_lesson else None,
        "new_achievements": [
            {
                "slug": ua.achievement.slug,
                "title": ua.achievement.title,
                "icon": ua.achievement.icon,
                "tier": ua.achievement.tier,
            }
            for ua in newly
        ],
        "message": (
            f"Day {day} complete. Day {next_lesson.day_number} is now unlocked."
            if next_lesson
            else "You have completed the final day. Your capstone is waiting."
        ),
    }
