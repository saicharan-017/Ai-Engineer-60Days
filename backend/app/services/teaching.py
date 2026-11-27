"""The interactive teaching engine.

The rule-based coach is a first-class tutor, not an error state. It teaches with
questions, evaluates answers, adapts explanations, and records every attempt.
When an LLM provider is configured it adds richer explanations while the
application still controls the question/answer state machine.
"""
from __future__ import annotations

import re
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import (
    AIMentorConversation,
    AIMentorMessage,
    LearningProgress,
    Lesson,
    LessonQuestion,
    LessonSection,
    QuestionAttempt,
    QuizAttempt,
    SkillMastery,
    User,
    UserProfile,
    utcnow,
)
from ..content.interviews import INTERVIEW_TRACKS
from . import ai
from .grading import analyze_error, grade_answer, reveal_question
from .progress import (
    award_xp,
    get_profile,
    log_activity,
    skill_snapshot,
    update_mastery,
    weak_concepts,
)

MODES = {
    "beginner": "Explain simply, as if the student has never programmed before. Define every term.",
    "technical": "Give the precise technical explanation, including terminology and edge cases.",
    "analogy": "Explain through a concrete everyday analogy first, then connect it to code.",
    "visual": "Describe the flow step by step as a diagram in text, using arrows and boxes.",
    "interview": "Explain how to answer this in an AI engineering interview, with the key phrases an interviewer expects.",
    "hint": "Give a small nudge toward the answer. Never reveal the full solution.",
    "debug": "Diagnose the error like a patient senior engineer.",
}

HELP_WORDS = re.compile(
    r"\b(explain|simpler|confus|don'?t understand|do not understand|not clear|another example|"
    r"example|why|what|how|where|hint|clue|stuck|help|real.?world|analogy|visual|interview|"
    r"rephrase|again|teach)\b",
    re.IGNORECASE,
)


def lesson_context(lesson: Lesson | None, max_chars: int = 7000) -> str:
    if not lesson:
        return "The student is browsing the platform without a specific lesson open."
    parts = [f"Day {lesson.day_number}: {lesson.title}", f"Goal: {lesson.goal}"]
    for section in lesson.sections:
        if section.kind == "practice":
            continue
        parts.append(f"\n## {section.title}\n{section.body[:1200]}")
        if section.code:
            parts.append(f"```python\n{section.code[:800]}\n```")
        if section.output:
            parts.append(f"Output:\n{section.output[:300]}")
    return "\n".join(parts)[:max_chars]


def _student_context(db: Session, user: User, lesson: Lesson | None) -> str:
    profile = get_profile(db, user)
    weak = weak_concepts(db, user.id, 3)
    skills = [s for s in skill_snapshot(db, user.id) if s["sample_size"]]
    bits = [
        f"Student name: {profile.display_name}",
        f"Target role: {profile.target_role}",
        f"XP: {profile.xp}, streak: {profile.streak} study days",
        f"Current lesson: {('Day ' + str(lesson.day_number) + ' — ' + lesson.title) if lesson else 'none'}",
    ]
    if skills:
        bits.append("Skill mastery: " + ", ".join(f"{s['skill']} {s['mastery']}%" for s in skills))
    if weak:
        bits.append("Recent mistakes: " + ", ".join(f"{w['concept']} ({w['mistakes']})" for w in weak))
    return "\n".join(bits)


def _answer_text(question: LessonQuestion) -> str:
    data = question.answer or {}
    if isinstance(data.get("index"), int) and question.options and 0 <= data["index"] < len(question.options):
        return question.options[data["index"]]
    if data.get("accept"):
        return str(data["accept"][0])
    if data.get("value") is not None:
        return str(data["value"])
    if data.get("order"):
        return str(data["order"])
    if data.get("contains"):
        return "A solution using: " + ", ".join(data["contains"])
    return ""


def _next_question(lesson: Lesson | None, asked: list[int], exclude: int | None = None) -> LessonQuestion | None:
    if not lesson:
        return None
    for question in lesson.questions:
        if question.id in asked or question.id == exclude:
            continue
        return question
    return None


def _question_block(question: LessonQuestion | None, prefix: str = "Quick check") -> str:
    if not question:
        return ""
    return f"\n\n**{prefix}:** {question.prompt}"


def _relevant_section(lesson: Lesson | None, concept: str = "", mode: str = "beginner") -> LessonSection | None:
    if not lesson:
        return None
    wanted_kind = {
        "analogy": "analogy",
        "beginner": "concept",
        "technical": "mechanics",
        "visual": "mechanics",
        "interview": "summary",
    }.get(mode)
    candidates = list(lesson.sections)
    if concept:
        for section in candidates:
            if concept.lower() in (section.title + " " + section.body).lower():
                return section
    if wanted_kind:
        for section in candidates:
            if section.kind == wanted_kind:
                return section
    return candidates[0] if candidates else None


def _explanation(lesson: Lesson | None, concept: str, mode: str) -> str:
    section = _relevant_section(lesson, concept, mode)
    if not section:
        return "Let's break this down into a smaller piece. Tell me the part that feels unclear and I will start there."
    body = section.body.strip()
    chunks = [body]
    if section.code:
        chunks.append(f"```python\n{section.code}\n```")
    if section.output and mode in {"technical", "beginner"}:
        chunks.append(f"Expected output:\n```\n{section.output}\n```")
    if mode == "interview" and lesson:
        chunks.append(
            f"In an interview, anchor your answer on **{lesson.skills[0] if lesson.skills else 'the core concept'}**, "
            "state the trade-off, and give one concrete example from a project."
        )
    if mode == "analogy" and lesson:
        analogy = next((s for s in lesson.sections if s.kind == "analogy"), None)
        if analogy and analogy is not section:
            chunks.append(analogy.body)
    return "\n\n".join(chunks)


def _create_question_attempt(
    db: Session, user: User, question: LessonQuestion, answer: Any, correct: bool, context: str = "mentor"
) -> None:
    db.add(
        QuestionAttempt(
            user_id=user.id,
            question_id=question.id,
            lesson_id=question.lesson_id,
            context=context,
            answer=answer if isinstance(answer, (dict, list, str, int, float)) else {"value": str(answer)},
            is_correct=correct,
            concept=question.concept,
        )
    )
    update_mastery(db, user, question.skill, correct, question.concept)
    db.flush()


def _is_answer_like(content: str) -> bool:
    stripped = content.strip()
    if len(stripped) < 1:
        return False
    if stripped.endswith("?"):
        return False
    if HELP_WORDS.search(stripped) and len(stripped.split()) > 3:
        return False
    return True


def local_mentor_reply(
    db: Session,
    user: User,
    conversation: AIMentorConversation,
    content: str,
    mode: str,
) -> tuple[str, dict]:
    lesson = conversation.lesson
    context = dict(conversation.context or {})
    asked = list(context.get("asked", []))
    pending_id = context.get("pending_question_id")
    pending = db.get(LessonQuestion, pending_id) if pending_id else None
    intent = "answer" if pending and _is_answer_like(content) and mode not in {"hint"} else "explain"
    if mode in {"hint", "debug"}:
        intent = "hint" if mode == "hint" else "debug"
    if re.search(r"\b(hint|clue|stuck|nudge)\b", content, re.IGNORECASE):
        intent = "hint"
    if re.search(r"\b(simpler|confus|don'?t understand|not clear|rephrase|teach me|explain)\b", content, re.IGNORECASE):
        intent = "explain"

    meta: dict[str, Any] = {"provider": "curriculum-coach", "mode": mode, "intent": intent, "lesson_id": lesson.id if lesson else None}
    profile = get_profile(db, user)

    if intent == "hint":
        if pending:
            hint = pending.misconception or pending.explanation
            hint = hint.split(".")[0].strip()
            reply = (
                f"Let's not jump to the answer. For **{pending.concept}**, think about this: "
                f"{hint}.\n\nTry the question again — what do you think?"
            )
            meta["question_id"] = pending.id
        elif lesson:
            section = _relevant_section(lesson, "", "beginner")
            reply = (
                "Here is a hint, not the solution: focus on the goal of this step — "
                f"{section.title.lower() if section else lesson.goal}.\n\n"
                "What is the smallest first step you can write? Tell me your idea and I'll check it."
            )
        else:
            reply = "Tell me which lesson or exercise you are working on, and I'll give you a nudge without spoiling the answer."
        return reply, meta

    if intent == "debug":
        error = content
        analysis = analyze_error("", error)
        reply = (
            f"**What happened:** {analysis['what_happened']}\n\n"
            f"**Why:** {analysis['why']}\n\n"
            f"**First move:** {analysis['hint'] or analysis['how_to_fix']}"
        )
        meta["debug"] = analysis
        return reply, meta

    if intent == "answer" and pending:
        submitted = {"text": content}
        correct = grade_answer(pending.kind, pending.options or [], pending.answer or {}, submitted)
        _create_question_attempt(db, user, pending, submitted, correct)
        asked.append(pending.id)
        meta["correct"] = correct
        meta["question_id"] = pending.id
        meta["concept"] = pending.concept
        if correct:
            reply = (
                f"Exactly — {pending.explanation or 'that reasoning is sound.'}\n\n"
                f"The key idea is **{pending.concept}**, and you just applied it correctly."
            )
        else:
            answer_text = _answer_text(pending)
            reply = (
                "Not quite, and that's useful information — it tells us exactly what to repair.\n\n"
                f"**Where the reasoning breaks:** {pending.misconception or 'the distinction in this concept is easy to miss.'}\n\n"
                f"**Correct reasoning:** {pending.explanation or 'Review the concept and try once more.'}"
            )
            if answer_text:
                reply += f"\n\n**Answer:** {answer_text}"
        next_question = _next_question(lesson, asked)
        meta["next_question_id"] = next_question.id if next_question else None
        if next_question:
            asked.append(next_question.id)
            context.update({"pending_question_id": next_question.id, "asked": asked})
            reply += _question_block(next_question, "Let's verify with another one")
        else:
            context.update({"pending_question_id": None, "asked": asked})
            reply += "\n\nYou have worked through every check for this lesson. A good next step is the practice lab, then the daily knowledge check."
            meta["completed_questions"] = True
        conversation.context = context
        db.flush()
        return reply, meta

    # Explanation path
    concept = pending.concept if pending else ""
    explanation = _explanation(lesson, concept, mode)
    intro = {
        "analogy": "Let's use an everyday analogy.",
        "interview": "Here is how to frame this for an interview.",
        "visual": "Let's trace it as a flow.",
        "technical": "Here is the precise version.",
        "beginner": "Let's make this simpler.",
    }.get(mode, "Here is another angle.")
    reply = f"{intro}\n\n{explanation}"
    if pending:
        reply += _question_block(pending, "Now back to the check")
        meta["question_id"] = pending.id
    else:
        next_question = _next_question(lesson, asked)
        if next_question:
            asked.append(next_question.id)
            context.update({"pending_question_id": next_question.id, "asked": asked})
            conversation.context = context
            reply += _question_block(next_question, "Your next check")
            meta["question_id"] = next_question.id
            meta["next_question_id"] = next_question.id
        elif lesson:
            reply += (
                "\n\nYou've answered the checks for this lesson. Ask me for a real-world example, a harder question, "
                "or paste an error and we'll debug it together."
            )
    db.flush()
    return reply, meta


def mentor_system_prompt(db: Session, user: User, lesson: Lesson | None, mode: str, pending: LessonQuestion | None) -> str:
    mode_text = MODES.get(mode, MODES["beginner"])
    pending_text = ""
    if pending:
        pending_text = (
            f"\nThe application is currently testing the student on this question: \"{pending.prompt}\". "
            "Do NOT answer it, do not reveal its answer, and do not ask a new question at the end — "
            "the application appends the check itself."
        )
    return f"""You are Maya, a patient senior AI engineer and teacher inside AI Engineer 60.
You teach absolute beginners using small steps, concrete examples, and honest debugging.
{_student_context(db, user, lesson)}

Teaching rules:
- {mode_text}
- Use the supplied lesson material as the source of truth. Do not invent curriculum facts.
- Prefer short paragraphs, numbered steps, and small Python examples with expected output.
- When the student is wrong, name the precise misconception and re-teach it differently. Never shame them.
- Never claim code passed unless execution output confirms it.
- Keep the response under 280 words. Markdown is allowed.
- Do not end with a question.{pending_text}

LESSON MATERIAL:
{lesson_context(lesson)}
"""


def mentor_ai_system_prompt(
    db: Session,
    user: User,
    lesson: Lesson | None,
    mode: str,
    pending: LessonQuestion | None,
    *,
    intent: str,
    meta: dict[str, Any],
    coach_reply: str,
    answered: LessonQuestion | None = None,
) -> str:
    """Wrap the base tutor prompt with turn-specific guardrails.

    The application owns grading, question state, and curriculum facts. The
    model owns tone, clarity, and adaptation. This keeps generative replies
    useful without letting them change an answer verdict or skip a check.
    """
    base = mentor_system_prompt(db, user, lesson, mode, pending)
    reference = (coach_reply or "").strip()[:1800]

    if intent == "answer":
        verdict = "correct" if meta.get("correct") else "not correct"
        rules = [
            f"The application already graded this answer as {verdict}. Do not re-grade it or argue with the verdict.",
            "Paraphrase the delivery, but keep every curriculum fact below exact.",
        ]
        if meta.get("correct"):
            rules.append("Confirm the result, then add one useful detail that deepens understanding.")
        else:
            if answered:
                rules.append(f"Name this misconception: {answered.misconception or 'the key distinction was missed'}.")
                rules.append(f"Preserve this correct reasoning: {answered.explanation or 'review the concept and try again'}.")
                answer_text = _answer_text(answered)
                if answer_text:
                    rules.append(f"Preserve this correct answer verbatim: {answer_text}")
        extra = (
            "The curriculum coach produced this reference reply:\n"
            f'"""{reference}"""\n'
            "Rewrite it warmly and concisely. Do not append a new check question; the application does that."
        )
    elif intent == "debug":
        analysis = meta.get("debug") if isinstance(meta.get("debug"), dict) else {}
        rules = [
            "Treat the deterministic diagnosis below as the source of truth.",
            f"What happened: {analysis.get('what_happened') or 'the code did not behave as expected'}.",
            f"Why: {analysis.get('why') or 'the code assumed something the runtime did not guarantee'}.",
            f"First move: {analysis.get('hint') or analysis.get('how_to_fix') or 'reproduce the error and inspect the first wrong assumption'}.",
            "Explain like a patient senior engineer. Never claim code passed unless execution output confirms it.",
            "Do not paste a full corrected file unless the learner explicitly asks for one.",
        ]
        extra = (
            "The curriculum coach produced this reference reply:\n"
            f'"""{reference}"""\n'
            "Rewrite it with a clear diagnosis and one concrete next action."
        )
    elif intent == "hint":
        rules = [
            "Give one small nudge, not the solution.",
            "Never reveal the exact answer, full explanation, or finished code.",
            "For this turn only, ending with an invitation to try again is fine.",
        ]
        if pending:
            nudge = (pending.misconception or pending.explanation or "").split(".")[0].strip()
            if nudge:
                rules.append(f"Build the nudge around: {nudge}")
        extra = (
            "The curriculum coach produced this reference reply:\n"
            f'"""{reference}"""\n'
            "Keep the same level of help, but make the wording feel like a supportive human tutor."
        )
    else:
        rules = [
            "Teach the idea the learner asked about, using the supplied lesson material as the source of truth.",
            "Honour the requested mode (analogy, visual, technical, interview, beginner) when one is set.",
            "Do not answer the pending check; the application appends it after your reply.",
        ]
        extra = (
            "The curriculum coach produced this reference reply:\n"
            f'"""{reference}"""\n'
            "You may improve the explanation, but never replace it with a different curriculum claim."
        )

    return base + "\n\nTURN-SPECIFIC RULES:\n" + "\n".join(f"- {rule}" for rule in rules) + "\n\n" + extra


def finalize_ai_mentor_reply(
    db: Session, text: str, meta: dict[str, Any], pending: LessonQuestion | None
) -> str:
    """Re-attach deterministic facts and the current check after an AI reply."""
    final = (text or "").strip()
    intent = meta.get("intent")

    if intent == "answer":
        answered_id = meta.get("question_id")
        answered = db.get(LessonQuestion, answered_id) if answered_id else pending
        if meta.get("correct"):
            concept = meta.get("concept") or (answered.concept if answered else "this idea")
            tail = f"The app recorded this as a correct check on **{concept}**."
        else:
            parts: list[str] = []
            lowered = final.lower()
            if answered:
                if "where the reasoning breaks" not in lowered:
                    parts.append(
                        f"**Where the reasoning breaks:** {answered.misconception or 'the key distinction in this concept is easy to miss.'}"
                    )
                if "correct reasoning" not in lowered:
                    parts.append(
                        f"**Correct reasoning:** {answered.explanation or 'Review this idea and try once more.'}"
                    )
                answer_text = _answer_text(answered)
                if answer_text and answer_text.lower() not in lowered:
                    parts.append(f"**Answer:** {answer_text}")
            tail = "\n\n".join(parts)
        if tail and tail.lower() not in final.lower():
            final += "\n\n" + tail
    elif intent == "debug":
        analysis = meta.get("debug") if isinstance(meta.get("debug"), dict) else {}
        first_move = analysis.get("hint") or analysis.get("how_to_fix") or ""
        if first_move and first_move.lower() not in final.lower():
            final += f"\n\n**First move:** {first_move}"
    elif intent == "hint" and pending:
        nudge = (pending.misconception or pending.explanation or "").split(".")[0].strip()
        if nudge and nudge.lower() not in final.lower():
            final += f"\n\nThink about **{pending.concept}**: {nudge}. Try it once more."

    next_id = meta.get("next_question_id")
    next_question = db.get(LessonQuestion, next_id) if next_id else None
    if next_question and next_question.prompt not in final:
        final += _question_block(next_question, "Let's verify with another one")
    elif pending and intent != "answer" and pending.prompt not in final:
        final += _question_block(pending, "Now back to the check")

    if meta.get("completed_questions"):
        tail = (
            "You have worked through every check for this lesson. "
            "A good next step is the practice lab, then the daily knowledge check."
        )
        if tail.lower() not in final.lower():
            final += "\n\n" + tail
    elif not next_question and not pending and "**" not in final[-300:]:
        final += "\n\nWhen you are ready, move to the practice lab, then take the daily knowledge check."
    return final


def build_ai_messages(conversation: AIMentorConversation, limit: int = 12) -> list[dict]:
    history = conversation.messages[-limit:]
    messages = []
    for message in history:
        if message.role not in {"user", "assistant"}:
            continue
        messages.append({"role": message.role, "content": message.content[:4000]})
    return messages


# ---------------------------------------------------------------------------
# Mock interviews
# ---------------------------------------------------------------------------


def interview_intro(track: str, profile: UserProfile) -> str:
    info = INTERVIEW_TRACKS[track]
    first = info["questions"][0]
    return (
        f"Let's run a **{info['title']}** mock interview, {profile.display_name}. "
        "I will ask one question at a time, wait for your answer, then give you scored feedback and a stronger model answer. "
        "Answer in your own words; I care about reasoning more than perfect phrasing.\n\n"
        f"**Question 1 of {len(info['questions'])}:** {first['q']}"
    )


def interview_question_message(track: str, index: int) -> str:
    info = INTERVIEW_TRACKS[track]
    question = info["questions"][index]
    return f"**Question {index + 1} of {len(info['questions'])}:** {question['q']}"


def deterministic_interview_score(answer: str, concepts: list[str]) -> tuple[int, list[str], list[str]]:
    text = answer.lower()
    found = [c for c in concepts if c.lower() in text]
    missing = [c for c in concepts if c.lower() not in text]
    coverage = len(found) / max(1, len(concepts))
    length_factor = min(1.0, len(answer.split()) / 25)
    score = round(min(10, coverage * 8 + length_factor * 2))
    if len(answer.strip()) < 12:
        score = min(score, 3)
    return score, found, missing


async def evaluate_interview_answer(
    db: Session,
    user: User,
    track: str,
    index: int,
    answer: str,
) -> dict:
    info = INTERVIEW_TRACKS[track]
    question = info["questions"][index]
    score, found, missing = deterministic_interview_score(answer, question["concepts"])
    strengths = [f"You covered: {', '.join(found)}"] if found else ["You gave a direct answer."]
    gaps = [f"Missing: {', '.join(missing)}"] if missing else []
    feedback = (
        f"**Score: {score}/10.** "
        + ("A solid answer — you named the core ideas. " if score >= 7 else "This needs another pass. ")
        + (f"Your answer covered **{', '.join(found)}**. " if found else "Name the key concepts explicitly. ")
        + (f"Also mention **{', '.join(missing)}** to make the answer complete. " if missing else "")
    )
    provider = "curriculum-coach"
    response = await ai.complete(
        "You are a strict but encouraging AI engineering interviewer. Return JSON only.",
        [
            {
                "role": "user",
                "content": (
                    f"Question: {question['q']}\nRubric concepts: {', '.join(question['concepts'])}\n"
                    f"Model answer: {question['model']}\nCandidate answer: {answer}\n\n"
                    'Return {"score": 0-10, "strengths": ["..."], "gaps": ["..."], "feedback": "2-3 sentences"}'
                ),
            }
        ],
        json_mode=True,
        temperature=0.2,
        max_tokens=400,
    )
    if not response.fallback:
        parsed = ai.parse_json_object(response.text)
        if parsed and isinstance(parsed.get("score"), (int, float)):
            score = max(0, min(10, int(round(parsed["score"]))))
            strengths = [str(s) for s in parsed.get("strengths", [])][:4] or strengths
            gaps = [str(g) for g in parsed.get("gaps", [])][:4] or gaps
            feedback = str(parsed.get("feedback") or feedback)[:1500]
            provider = response.provider
    return {
        "score": score,
        "strengths": strengths,
        "gaps": gaps,
        "feedback": feedback,
        "model_answer": question["model"],
        "question": question["q"],
        "provider": provider,
    }


def finalize_interview(
    db: Session,
    user: User,
    conversation: AIMentorConversation,
    scores: list[int],
    total_questions: int,
) -> tuple[QuizAttempt, str]:
    track = (conversation.context or {}).get("track", "ai_engineer")
    info = INTERVIEW_TRACKS.get(track, INTERVIEW_TRACKS["ai_engineer"])
    max_score = max(1, total_questions * 10)
    score = sum(scores)
    accuracy = round(score / max_score, 4) if max_score else 0
    passed = accuracy >= 0.75 and len(scores) >= 3
    weak = []
    if accuracy < 0.75:
        weak = [info["title"], "Structured answers", "Trade-off reasoning"]
    attempt = QuizAttempt(
        user_id=user.id,
        conversation_id=conversation.id,
        kind="mock",
        title=info["title"],
        score=score,
        max_score=max_score,
        accuracy=accuracy,
        passed=passed,
        answers=[],
        weak_topics=weak,
        completed_at=utcnow(),
        feedback=f"Mock interview completed with {len(scores)} answers.",
    )
    db.add(attempt)
    db.flush()
    update_mastery(db, user, info["skill"], passed, "Mock interview")
    log_activity(
        db,
        user,
        kind="mock_interview",
        title=f"Mock interview: {info['title']}",
        detail=f"Scored {score}/{max_score}",
        xp=30 if passed else 0,
        accuracy=accuracy,
        ref_id=attempt.id,
    )
    if passed:
        award_xp(db, user, 30, kind="mock_interview", title=f"Passed {info['title']}", ref_id=attempt.id)
    context = dict(conversation.context or {})
    context.update({"status": "completed", "score": score, "max_score": max_score, "attempt_id": attempt.id})
    conversation.context = context
    conversation.title = f"{info['title']} · {round(accuracy * 100)}%"
    db.flush()
    verdict = "Passed" if passed else "Needs practice"
    report = (
        f"### Interview report — {verdict}\n\n"
        f"**Overall: {score}/{max_score} ({round(accuracy * 100)}%).** "
        "The mastery threshold is 75%.\n\n"
        + ("You demonstrated interview-ready reasoning. Keep practising concise trade-off statements." if passed
           else "Focus on naming the key concepts explicitly, adding one concrete example, and stating a trade-off. "
                "Revisit the related lessons, then retake this interview — it does not consume any streak or XP.")
        + "\n\nA useful drill: answer each question aloud in under 90 seconds, then compare with the model answers."
    )
    return attempt, report
