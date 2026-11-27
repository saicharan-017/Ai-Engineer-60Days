from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import (
    Assessment,
    CodingSubmission,
    Module,
    QuizAttempt,
    User,
    utcnow,
)
from ..schemas import WeeklySubmitRequest
from ..services.gamification import evaluate_achievements
from ..services.grading import grade_answer, public_question
from ..services.progress import award_xp, canonical_skill, log_activity, refresh_streak, update_mastery
from .helpers import attempt_history, iso, serialize_assessment

router = APIRouter(prefix="/assessments", tags=["assessments"])


def _assessment_or_404(db: Session, slug: str) -> Assessment:
    assessment = db.execute(select(Assessment).where(Assessment.slug == slug)).scalar_one_or_none()
    if not assessment or not assessment.is_published:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return assessment


@router.get("")
def list_assessments(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    weeks = {
        module.week_number: module.title
        for module in db.execute(select(Module)).scalars().all()
    }
    rows = db.execute(
        select(Assessment).where(Assessment.is_published.is_(True)).order_by(Assessment.week_number)
    ).scalars().all()
    items = []
    for assessment in rows:
        payload = serialize_assessment(db, user.id, assessment)
        payload["week_title"] = weeks.get(assessment.week_number, f"Week {assessment.week_number}")
        items.append(payload)
    passed = sum(1 for item in items if item["passed"])
    return {
        "items": items,
        "total": len(items),
        "passed": passed,
        "best_average": round(sum(item["best_accuracy"] for item in items) / len(items)) if items else 0,
        "history": attempt_history(db, user.id, 12),
    }


@router.get("/history")
def history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"items": attempt_history(db, user.id, 40)}


@router.get("/{slug}")
def assessment_detail(slug: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    assessment = _assessment_or_404(db, slug)
    payload = serialize_assessment(db, user.id, assessment, detail=True)
    module = db.execute(
        select(Module).where(Module.week_number == assessment.week_number)
    ).scalar_one_or_none()
    payload["week_title"] = module.title if module else f"Week {assessment.week_number}"
    payload["instructions"] = [
        f"{len(assessment.questions)} concept questions, each worth 1 point.",
        (
            f"The linked Arena problem is worth 5 points. Solve it and submit the accepted submission with this check."
            if assessment.coding_problem
            else "Concept questions only."
        ),
        f"Mastery threshold: {round(assessment.pass_threshold * 100)}%. Retakes are unlimited.",
        "Explanations unlock after you submit. No answers are sent to the browser before grading.",
    ]
    return payload


@router.post("/{slug}/start")
def start_assessment(slug: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    assessment = _assessment_or_404(db, slug)
    payload = serialize_assessment(db, user.id, assessment, detail=True)
    payload["started_at"] = utcnow().isoformat()
    payload["deadline"] = (utcnow() + timedelta(minutes=assessment.duration_minutes)).isoformat()
    return payload


@router.post("/{slug}/submit")
def submit_assessment(
    slug: str,
    payload: WeeklySubmitRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    assessment = _assessment_or_404(db, slug)
    questions = {question.id: question for question in assessment.questions}
    submitted: dict[int, dict] = {}
    for item in payload.answers:
        try:
            question_id = int(item.get("question_id"))
        except (TypeError, ValueError, AttributeError):
            continue
        if question_id in questions:
            submitted[question_id] = item
    if len(submitted) < max(1, len(questions) // 2):
        raise HTTPException(status_code=422, detail="Answer at least half of the questions before submitting")

    graded = []
    concept_score = 0.0
    weak_topics: list[str] = []
    for question in assessment.questions:
        item = submitted.get(question.id)
        if not item:
            concept_score += 0
            weak_topics.append(question.concept)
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
                    "points": 0,
                    "max_points": question.points,
                }
            )
            continue
        raw = item.get("answer")
        correct = grade_answer(question.kind, question.options or [], question.answer or {}, raw)
        if correct:
            concept_score += question.points
        else:
            weak_topics.append(question.concept)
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
                "points": question.points if correct else 0,
                "max_points": question.points,
            }
        )

    coding_points = 0.0
    coding_accepted = False
    coding_submission = None
    if assessment.coding_problem:
        if payload.coding_submission_id:
            coding_submission = db.get(CodingSubmission, payload.coding_submission_id)
            if not coding_submission or coding_submission.user_id != user.id:
                raise HTTPException(status_code=400, detail="That coding submission does not belong to you")
            if coding_submission.problem_id != assessment.coding_problem_id:
                raise HTTPException(status_code=400, detail="That submission is for a different problem")
            coding_accepted = coding_submission.status == "accepted"
            coding_points = 5.0 if coding_accepted else 0.0
        else:
            # A prior accepted submission for the linked problem also counts.
            coding_submission = db.execute(
                select(CodingSubmission)
                .where(
                    CodingSubmission.user_id == user.id,
                    CodingSubmission.problem_id == assessment.coding_problem_id,
                    CodingSubmission.status == "accepted",
                )
                .order_by(CodingSubmission.created_at.desc())
            ).scalars().first()
            if coding_submission:
                coding_accepted = True
                coding_points = 5.0

    concept_total = sum(question.points for question in assessment.questions) or 0
    coding_weight = 5.0 if assessment.coding_problem else 0.0
    max_score = concept_total + coding_weight
    score = concept_score + coding_points
    accuracy = round(score / max_score, 4) if max_score else 0
    passed = accuracy >= assessment.pass_threshold
    if assessment.coding_problem and (assessment.config or {}).get("coding_required") and not coding_accepted:
        passed = False
        weak_topics.append("Linked coding challenge not accepted")

    feedback = (
        f"{score:g}/{max_score:g} ({round(accuracy * 100)}%). "
        + ("Mastery check passed — this week's skills are moving to long-term memory. " if passed else "Not at mastery yet. Review the explanations, then retake without penalty. ")
        + (f"Coding challenge: {'accepted' if coding_accepted else 'not yet accepted'}. " if assessment.coding_problem else "")
        + (f"Repair focus: {', '.join(dict.fromkeys(weak_topics))[:220]}." if weak_topics else "No weak concepts detected.")
    )
    attempt = QuizAttempt(
        user_id=user.id,
        assessment_id=assessment.id,
        kind="weekly",
        title=assessment.title,
        score=score,
        max_score=max_score,
        accuracy=accuracy,
        passed=passed,
        answers=graded,
        weak_topics=list(dict.fromkeys(weak_topics)),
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
            120,
            kind="assessment",
            title=f"Passed {assessment.title}",
            ref_id=assessment.id,
            detail=f"{round(accuracy * 100)}% mastery",
            once=True,
            accuracy=accuracy,
            minutes=max(1, payload.time_taken_seconds // 60),
        )
        log_activity(
            db,
            user,
            kind="quiz",
            title=assessment.title,
            detail=feedback,
            ref_id=attempt.id,
            accuracy=accuracy,
            meta={"week": assessment.week_number, "passed": True},
        )
    else:
        log_activity(
            db,
            user,
            kind="quiz",
            title=f"Retake needed: {assessment.title}",
            detail=feedback,
            ref_id=attempt.id,
            accuracy=accuracy,
            meta={"week": assessment.week_number, "passed": False},
        )
    refresh_streak(db, user)
    newly = evaluate_achievements(db, user)
    db.commit()
    return {
        "attempt_id": attempt.id,
        "score": score,
        "max_score": max_score,
        "concept_score": concept_score,
        "concept_total": concept_total,
        "coding_points": coding_points,
        "coding_accepted": coding_accepted,
        "accuracy": round(accuracy * 100),
        "passed": passed,
        "xp_awarded": xp,
        "feedback": feedback,
        "weak_topics": list(dict.fromkeys(weak_topics)),
        "questions": graded,
        "new_achievements": [
            {"slug": ua.achievement.slug, "title": ua.achievement.title, "tier": ua.achievement.tier}
            for ua in newly
        ],
        "next_step": "continue" if passed else "review",
    }
