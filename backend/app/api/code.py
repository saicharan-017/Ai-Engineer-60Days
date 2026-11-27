from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import enforce_rate_limit, get_current_user
from ..models import CodingProblem, CodeSnippet, LearningActivity, Lesson, User, utcnow
from ..schemas import DebugRequest, RunCodeRequest, SaveSnippetRequest
from ..services.execution import execute_python
from ..services.grading import analyze_error
from ..services.progress import log_activity
from .helpers import get_lesson, iso

router = APIRouter(tags=["code"])


def _code_quota_used(db: Session, user: User) -> int:
    today = utcnow().date()
    return db.execute(
        select(func.count(LearningActivity.id)).where(
            LearningActivity.user_id == user.id,
            LearningActivity.kind.in_(["code_run", "problem_submit", "debug_run"]),
            LearningActivity.activity_date == today,
        )
    ).scalar_one()


def enforce_code_quota(db: Session, user: User) -> None:
    enforce_rate_limit(f"code:{user.id}", 12, 60, "You are running code very quickly. Wait a few seconds before the next run.")
    used = _code_quota_used(db, user)
    if used >= settings.code_daily_quota:
        raise HTTPException(
            status_code=429,
            detail=f"Daily execution limit reached ({settings.code_daily_quota} runs). It resets at midnight UTC.",
        )


@router.post("/code/run")
async def run_code(
    payload: RunCodeRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_code_quota(db, user)
    if payload.lesson_day is not None:
        get_lesson(db, payload.lesson_day)
    if payload.problem_slug:
        problem = db.execute(select(CodingProblem).where(CodingProblem.slug == payload.problem_slug)).scalar_one_or_none()
        if not problem:
            raise HTTPException(status_code=404, detail="Coding problem not found")
    result = await execute_python(payload.code, payload.stdin)
    log_activity(
        db,
        user,
        kind="code_run",
        title="Ran Python in the practice lab",
        detail=f"Status: {result.status}",
        minutes=0,
        meta={
            "lesson_day": payload.lesson_day,
            "problem_slug": payload.problem_slug,
            "status": result.status,
            "time_seconds": result.time_seconds,
        },
    )
    db.commit()
    return {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "compile_output": result.compile_output,
        "status": result.status,
        "description": result.description,
        "time_seconds": result.time_seconds,
        "memory_kb": result.memory_kb,
        "exit_code": result.exit_code,
        "provider": result.provider,
        "error_type": result.error_type,
        "debug": result.debug,
        "succeeded": result.succeeded,
    }


@router.post("/code/debug")
async def debug_code(
    payload: DebugRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_code_quota(db, user)
    problem = None
    if payload.problem_slug:
        problem = db.execute(select(CodingProblem).where(CodingProblem.slug == payload.problem_slug)).scalar_one_or_none()
    execution = None
    stderr = payload.error
    stdout = ""
    if not stderr.strip():
        execution = await execute_python(payload.code, payload.stdin)
        stderr = execution.stderr or execution.compile_output
        stdout = execution.stdout
        if execution.status == "service_unavailable":
            raise HTTPException(status_code=503, detail=execution.stderr or "Execution service is unavailable")
    analysis = analyze_error(payload.code, stderr, stdout)
    hint_lines = [
        f"**What happened:** {analysis['what_happened']}",
        f"**Why:** {analysis['why']}",
        f"**First move:** {analysis['hint'] or analysis['how_to_fix']}",
    ]
    if analysis.get("how_to_fix"):
        hint_lines.append(f"**Fix direction:** {analysis['how_to_fix']}")
    if analysis.get("corrected_example"):
        hint_lines.append(f"**Pattern to compare:**\n```python\n{analysis['corrected_example']}\n```")
    log_activity(
        db,
        user,
        kind="debug_run",
        title="Used the debugging clinic",
        detail=analysis.get("category", "Unknown"),
        meta={"problem_slug": payload.problem_slug, "category": analysis.get("category")},
    )
    db.commit()
    return {
        "analysis": analysis,
        "explanation": "\n\n".join(hint_lines),
        "execution": (
            {
                "stdout": execution.stdout,
                "stderr": execution.stderr,
                "status": execution.status,
                "time_seconds": execution.time_seconds,
            }
            if execution
            else None
        ),
        "problem": {"slug": problem.slug, "title": problem.title} if problem else None,
    }


@router.get("/code/snippets")
def list_snippets(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.execute(
        select(CodeSnippet).where(CodeSnippet.user_id == user.id).order_by(CodeSnippet.updated_at.desc())
    ).scalars().all()
    return {
        "items": [
            {
                "id": row.id,
                "title": row.title,
                "code": row.code,
                "lesson_id": row.lesson_id,
                "problem_id": row.problem_id,
                "created_at": iso(row.created_at),
                "updated_at": iso(row.updated_at),
            }
            for row in rows
        ]
    }


@router.post("/code/snippets", status_code=201)
def save_snippet(
    payload: SaveSnippetRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lesson = get_lesson(db, payload.lesson_day) if payload.lesson_day else None
    problem = None
    if payload.problem_slug:
        problem = db.execute(select(CodingProblem).where(CodingProblem.slug == payload.problem_slug)).scalar_one_or_none()
    snippet = CodeSnippet(
        user_id=user.id,
        lesson_id=lesson.id if lesson else None,
        problem_id=problem.id if problem else None,
        title=payload.title,
        code=payload.code,
    )
    db.add(snippet)
    db.commit()
    db.refresh(snippet)
    return {
        "id": snippet.id,
        "title": snippet.title,
        "created_at": iso(snippet.created_at),
        "message": "Snippet saved to your workspace.",
    }


@router.delete("/code/snippets/{snippet_id}")
def delete_snippet(snippet_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    snippet = db.get(CodeSnippet, snippet_id)
    if not snippet or snippet.user_id != user.id:
        raise HTTPException(status_code=404, detail="Snippet not found")
    db.delete(snippet)
    db.commit()
    return {"ok": True}
