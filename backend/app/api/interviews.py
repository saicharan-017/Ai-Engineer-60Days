from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..content.interviews import INTERVIEW_TRACKS
from ..database import get_db
from ..deps import enforce_rate_limit, get_current_user
from ..models import AIMentorConversation, AIMentorMessage, LearningActivity, QuizAttempt, User, utcnow
from ..schemas import ConversationCreate, InterviewAnswerRequest
from ..services.progress import get_profile
from ..services.teaching import (
    evaluate_interview_answer,
    finalize_interview,
    interview_intro,
    interview_question_message,
)
from .helpers import iso, serialize_conversation
from .mentor import _ai_quota_used

router = APIRouter(prefix="/interviews", tags=["interviews"])


def _track_or_404(track: str) -> dict:
    info = INTERVIEW_TRACKS.get(track)
    if not info:
        raise HTTPException(status_code=404, detail="Interview track not found")
    return info


def _conversation_or_404(db: Session, user: User, conversation_id: int) -> AIMentorConversation:
    conversation = db.get(AIMentorConversation, conversation_id)
    if not conversation or conversation.user_id != user.id or conversation.kind != "interview":
        raise HTTPException(status_code=404, detail="Interview session not found")
    return conversation


@router.get("/tracks")
def tracks(user: User = Depends(get_current_user)):
    return {
        "items": [
            {
                "id": key,
                "title": value["title"],
                "skill": value["skill"],
                "description": value["description"],
                "question_count": len(value["questions"]),
                "difficulties": [question.get("difficulty", "medium") for question in value["questions"]],
            }
            for key, value in INTERVIEW_TRACKS.items()
        ]
    }


@router.get("")
def history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conversations = db.execute(
        select(AIMentorConversation)
        .where(AIMentorConversation.user_id == user.id, AIMentorConversation.kind == "interview")
        .order_by(AIMentorConversation.updated_at.desc())
        .limit(20)
    ).scalars().all()
    attempts = db.execute(
        select(QuizAttempt)
        .where(
            QuizAttempt.user_id == user.id,
            QuizAttempt.kind == "mock",
            QuizAttempt.completed_at.is_not(None),
        )
        .order_by(QuizAttempt.completed_at.desc())
        .limit(20)
    ).scalars().all()
    return {
        "sessions": [
            {
                "id": conversation.id,
                "title": conversation.title,
                "track": (conversation.context or {}).get("track"),
                "status": (conversation.context or {}).get("status", "active"),
                "score": (conversation.context or {}).get("score"),
                "max_score": (conversation.context or {}).get("max_score"),
                "updated_at": iso(conversation.updated_at),
            }
            for conversation in conversations
        ],
        "results": [
            {
                "id": attempt.id,
                "title": attempt.title,
                "score": attempt.score,
                "max_score": attempt.max_score,
                "accuracy": round(attempt.accuracy * 100),
                "passed": attempt.passed,
                "completed_at": iso(attempt.completed_at),
                "feedback": attempt.feedback,
            }
            for attempt in attempts
        ],
    }


@router.post("/start", status_code=201)
def start_interview(
    payload: ConversationCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    track = payload.interview_track or "ai_engineer"
    info = _track_or_404(track)
    profile = get_profile(db, user)
    conversation = AIMentorConversation(
        user_id=user.id,
        kind="interview",
        title=f"{info['title']} · in progress",
        context={
            "track": track,
            "status": "active",
            "question_index": 0,
            "scores": [],
            "answers": [],
            "mode": "interview",
        },
    )
    db.add(conversation)
    db.flush()
    intro = interview_intro(track, profile)
    db.add(
        AIMentorMessage(
            conversation_id=conversation.id,
            role="assistant",
            content=intro,
            meta={"provider": "curriculum-coach", "intent": "interview_intro", "track": track},
        )
    )
    conversation.message_count = 1
    db.commit()
    db.refresh(conversation)
    return {
        "conversation": serialize_conversation(conversation),
        "track": {
            "id": track,
            "title": info["title"],
            "skill": info["skill"],
            "question_count": len(info["questions"]),
        },
        "status": "active",
        "question_index": 0,
    }


@router.get("/{conversation_id}")
def interview_detail(
    conversation_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = _conversation_or_404(db, user, conversation_id)
    context = conversation.context or {}
    track = context.get("track", "ai_engineer")
    info = INTERVIEW_TRACKS.get(track)
    return {
        "conversation": serialize_conversation(conversation),
        "track": {"id": track, "title": info["title"], "skill": info["skill"]} if info else None,
        "status": context.get("status", "active"),
        "question_index": context.get("question_index", 0),
        "question_count": len(info["questions"]) if info else 0,
        "scores": context.get("scores", []),
        "score": context.get("score"),
        "max_score": context.get("max_score"),
    }


@router.post("/{conversation_id}/answer")
async def answer_interview_question(
    conversation_id: int,
    payload: InterviewAnswerRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = _conversation_or_404(db, user, conversation_id)
    context = dict(conversation.context or {})
    if context.get("status") == "completed":
        raise HTTPException(status_code=400, detail="This interview is already complete. Start a new session to practise again.")
    track = context.get("track", "ai_engineer")
    info = _track_or_404(track)
    index = int(context.get("question_index", 0))
    if index >= len(info["questions"]):
        raise HTTPException(status_code=400, detail="There are no remaining questions in this interview")
    enforce_rate_limit(f"interview:{user.id}", 20, 60, "Give yourself a breath between answers.")
    if _ai_quota_used(db, user) >= settings.ai_daily_quota:
        raise HTTPException(
            status_code=429,
            detail=f"Daily AI limit reached ({settings.ai_daily_quota} requests). The interview can resume tomorrow.",
        )

    user_message = AIMentorMessage(
        conversation_id=conversation.id,
        role="user",
        content=payload.content.strip(),
        meta={"question_index": index},
    )
    db.add(user_message)
    db.flush()
    conversation.message_count = (conversation.message_count or 0) + 1

    result = await evaluate_interview_answer(db, user, track, index, payload.content.strip())
    scores = list(context.get("scores", []))
    scores.append(result["score"])
    answers = list(context.get("answers", []))
    answers.append(
        {
            "question": result["question"],
            "answer": payload.content.strip()[:4000],
            "score": result["score"],
            "strengths": result["strengths"],
            "gaps": result["gaps"],
        }
    )
    next_index = index + 1
    feedback_lines = [
        result["feedback"],
        f"**Stronger answer:** {result['model_answer']}",
    ]
    if result.get("strengths"):
        feedback_lines.insert(0, f"**What worked:** {'; '.join(result['strengths'])}")
    if result.get("gaps"):
        feedback_lines.insert(1, f"**To add:** {'; '.join(result['gaps'])}")
    completed = payload.finish or next_index >= len(info["questions"])
    if completed:
        attempt, report = finalize_interview(db, user, conversation, scores, len(info["questions"]))
        content = "\n\n".join(feedback_lines) + "\n\n---\n\n" + report
        db.add(
            AIMentorMessage(
                conversation_id=conversation.id,
                role="assistant",
                content=content,
                meta={
                    "provider": result.get("provider"),
                    "intent": "interview_report",
                    "attempt_id": attempt.id,
                    "score": attempt.score,
                    "max_score": attempt.max_score,
                    "passed": attempt.passed,
                },
            )
        )
        conversation.message_count = (conversation.message_count or 0) + 1
        conversation.updated_at = utcnow()
        db.commit()
        return {
            "feedback": "\n\n".join(feedback_lines),
            "report": report,
            "completed": True,
            "score": attempt.score,
            "max_score": attempt.max_score,
            "accuracy": round(attempt.accuracy * 100),
            "passed": attempt.passed,
            "attempt_id": attempt.id,
            "question_index": len(info["questions"]),
            "question_count": len(info["questions"]),
            "provider": result.get("provider"),
        }

    context.update(
        {
            "question_index": next_index,
            "scores": scores,
            "answers": answers,
            "status": "active",
        }
    )
    conversation.context = context
    next_question = info["questions"][next_index]
    content = "\n\n".join(feedback_lines) + "\n\n" + interview_question_message(track, next_index)
    db.add(
        AIMentorMessage(
            conversation_id=conversation.id,
            role="assistant",
            content=content,
            meta={
                "provider": result.get("provider"),
                "intent": "interview_feedback",
                "question_index": next_index,
                "score": result["score"],
            },
        )
    )
    conversation.message_count = (conversation.message_count or 0) + 1
    conversation.updated_at = utcnow()
    db.commit()
    return {
        "feedback": "\n\n".join(feedback_lines),
        "completed": False,
        "score": result["score"],
        "question_index": next_index,
        "question_count": len(info["questions"]),
        "next_question": next_question["q"],
        "next_question_number": next_index + 1,
        "provider": result.get("provider"),
    }
