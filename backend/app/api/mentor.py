from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import enforce_rate_limit, get_current_user
from ..models import (
    AIMentorConversation,
    AIMentorMessage,
    LearningActivity,
    Lesson,
    LessonQuestion,
    User,
    utcnow,
)
from ..schemas import ConversationCreate, MentorHintRequest, MentorMessageRequest
from ..services import ai
from ..services.grading import analyze_error, public_question
from ..services.progress import get_profile, log_activity, weak_concepts
from ..services.teaching import (
    build_ai_messages,
    finalize_ai_mentor_reply,
    local_mentor_reply,
    mentor_ai_system_prompt,
)
from .helpers import get_lesson, iso, serialize_conversation

router = APIRouter(prefix="/mentor", tags=["mentor"])


def _conversation_or_404(db: Session, user: User, conversation_id: int) -> AIMentorConversation:
    conversation = db.get(AIMentorConversation, conversation_id)
    if not conversation or conversation.user_id != user.id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation


def _ai_quota_used(db: Session, user: User) -> int:
    today = utcnow().date()
    return db.execute(
        select(func.count(LearningActivity.id)).where(
            LearningActivity.user_id == user.id,
            LearningActivity.kind == "mentor",
            LearningActivity.activity_date == today,
        )
    ).scalar_one()


@router.get("/conversations")
def list_conversations(
    kind: str | None = None,
    limit: int = Query(default=30, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(AIMentorConversation).where(AIMentorConversation.user_id == user.id)
    if kind:
        stmt = stmt.where(AIMentorConversation.kind == kind)
    rows = db.execute(stmt.order_by(AIMentorConversation.updated_at.desc()).limit(limit)).scalars().all()
    return {"items": [serialize_conversation(row, include_messages=False) for row in rows]}


@router.post("/conversations", status_code=201)
def create_conversation(
    payload: ConversationCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.kind == "interview":
        raise HTTPException(status_code=400, detail="Start mock interviews from the Mock Interview page")
    lesson = get_lesson(db, payload.lesson_day) if payload.lesson_day else None
    if lesson is None:
        lesson = db.execute(select(Lesson).order_by(Lesson.day_number)).scalars().first()
    conversation = AIMentorConversation(
        user_id=user.id,
        kind=payload.kind,
        title=payload.title or (f"Tutor · Day {lesson.day_number}" if lesson else "AI tutor session"),
        lesson_id=lesson.id if lesson else None,
        context={"mode": "beginner", "asked": [], "pending_question_id": None},
    )
    db.add(conversation)
    db.flush()
    profile = get_profile(db, user)
    if payload.kind == "debug":
        greeting = (
            f"Hi {profile.display_name}. I'm Maya, your debugging partner. Paste the broken code and the exact error, "
            "and I will help you find the first wrong assumption — not just hand you a corrected file."
        )
    else:
        greeting = (
            f"Hi {profile.display_name}. I'm Maya. We'll work through this one small step at a time. "
            "I will ask you a question, wait for your answer, and adjust based on what you say. "
            "You can ask for a hint, a simpler explanation, an analogy, or a worked example at any time."
        )
        first = lesson.questions[0] if lesson and lesson.questions else None
        if first:
            conversation.context = {
                "mode": "beginner",
                "asked": [first.id],
                "pending_question_id": first.id,
            }
            greeting += f"\n\n**First check:** {first.prompt}"
        elif lesson:
            greeting += f"\n\nWe are on **Day {lesson.day_number}: {lesson.title}**. What part should we unpack first?"
    message = AIMentorMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=greeting,
        meta={"provider": "curriculum-coach", "intent": "greeting", "lesson_id": lesson.id if lesson else None},
    )
    db.add(message)
    conversation.message_count = 1
    db.commit()
    db.refresh(conversation)
    return serialize_conversation(conversation)


@router.get("/conversations/{conversation_id}")
def conversation_detail(
    conversation_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = _conversation_or_404(db, user, conversation_id)
    data = serialize_conversation(conversation)
    if conversation.lesson:
        data["lesson"] = {
            "day": conversation.lesson.day_number,
            "title": conversation.lesson.title,
            "goal": conversation.lesson.goal,
            "skills": conversation.lesson.skills or [],
        }
    return data


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = _conversation_or_404(db, user, conversation_id)
    db.delete(conversation)
    db.commit()
    return {"ok": True}


@router.post("/conversations/{conversation_id}/messages")
async def send_message(
    conversation_id: int,
    payload: MentorMessageRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = _conversation_or_404(db, user, conversation_id)
    if conversation.kind == "interview":
        raise HTTPException(status_code=400, detail="Use the interview answer endpoint for mock interviews")
    enforce_rate_limit(f"mentor:{user.id}", 20, 60, "Maya needs a moment. Wait a few seconds between messages.")
    provider = ai.configured_provider()
    if provider != "local" and _ai_quota_used(db, user) >= settings.ai_daily_quota:
        raise HTTPException(
            status_code=429,
            detail=f"Daily AI tutor limit reached ({settings.ai_daily_quota} messages). The limit resets at midnight UTC.",
        )

    user_message = AIMentorMessage(
        conversation_id=conversation.id,
        role="user",
        content=payload.content.strip(),
        meta={"mode": payload.mode},
    )
    db.add(user_message)
    db.flush()
    conversation.message_count = (conversation.message_count or 0) + 1
    if conversation.title in {"AI tutor session", "New conversation"} or conversation.title.startswith("Tutor ·"):
        conversation.title = payload.content.strip()[:70]

    local_text, meta = local_mentor_reply(db, user, conversation, payload.content.strip(), payload.mode)
    final_text = local_text
    if provider != "local":
        pending_id = (conversation.context or {}).get("pending_question_id")
        pending = db.get(LessonQuestion, pending_id) if pending_id else None
        answered_id = meta.get("question_id")
        answered = db.get(LessonQuestion, answered_id) if answered_id else None
        system = mentor_ai_system_prompt(
            db,
            user,
            conversation.lesson,
            payload.mode,
            pending,
            intent=str(meta.get("intent") or "explain"),
            meta=meta,
            coach_reply=local_text,
            answered=answered,
        )
        history = build_ai_messages(conversation, 10)
        if not history or history[-1].get("content") != payload.content.strip():
            history.append({"role": "user", "content": payload.content.strip()})
        response = await ai.complete(system, history, temperature=0.5, max_tokens=800)
        meta["provider"] = response.provider if not response.fallback else "curriculum-coach"
        if not response.fallback and response.text:
            meta["model"] = response.model
            final_text = finalize_ai_mentor_reply(db, response.text, meta, pending)
        if response.error:
            meta["ai_notice"] = response.error

    assistant = AIMentorMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=final_text,
        meta=meta,
    )
    db.add(assistant)
    conversation.message_count = (conversation.message_count or 0) + 1
    conversation.updated_at = utcnow()
    log_activity(
        db,
        user,
        kind="mentor",
        title="Asked Maya for help",
        detail=payload.content.strip()[:160],
        meta={
            "conversation_id": conversation.id,
            "provider": meta.get("provider"),
            "mode": payload.mode,
            "intent": meta.get("intent"),
        },
    )
    db.commit()
    db.refresh(conversation)
    db.expire(conversation, ["messages"])
    return {
        "conversation_id": conversation.id,
        "message": {
            "id": assistant.id,
            "role": "assistant",
            "content": final_text,
            "meta": meta,
            "created_at": iso(assistant.created_at),
        },
        "context": conversation.context,
        "provider": meta.get("provider", "curriculum-coach"),
        "ai_notice": meta.get("ai_notice"),
    }


@router.post("/hint")
async def tutor_hint(
    payload: MentorHintRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lesson = get_lesson(db, payload.lesson_day) if payload.lesson_day else None
    question = db.get(LessonQuestion, payload.question_id) if payload.question_id else None
    if question and lesson and question.lesson_id != lesson.id:
        raise HTTPException(status_code=400, detail="That question does not belong to this lesson")
    if payload.code and payload.error:
        analysis = analyze_error(payload.code, payload.error)
        return {
            "hint": analysis["hint"] or analysis["how_to_fix"],
            "category": analysis["category"],
            "what_happened": analysis["what_happened"],
            "why": analysis["why"],
            "next_step": analysis["how_to_fix"],
            "question": public_question(question) if question else None,
            "provider": "debugger",
        }
    profile = get_profile(db, user)
    if question:
        nudge = (question.misconception or question.explanation or "").split(".")[0]
        hint = (
            f"Don't reach for the answer yet. Re-read the question and think about **{question.concept}**. "
            f"{nudge}. What is the first step you would try?"
        )
    elif lesson:
        weak = weak_concepts(db, user.id, 1)
        hint = (
            f"For **Day {lesson.day_number}: {lesson.title}**, start with the goal: {lesson.goal} "
            f"Write just the first line in the practice lab, then run it. If you get an error, paste it here."
        )
        if weak:
            hint += f" You have also missed questions about {weak[0]['concept']} before; connect this step to that idea."
    else:
        hint = (
            f"Tell me the lesson or problem you are on, {profile.display_name}. I will give you one small nudge, "
            "not the finished answer."
        )
    return {
        "hint": hint,
        "question": public_question(question) if question else None,
        "lesson": {"day": lesson.day_number, "title": lesson.title} if lesson else None,
        "provider": "curriculum-coach",
    }
