from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import Integer, case, func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import enforce_rate_limit, get_current_user
from ..models import CodingProblem, CodingSubmission, TestCaseResult, User
from ..schemas import RunCodeRequest, SubmitCodeRequest
from ..services.execution import execute_python, judge_submission
from ..services.progress import award_xp, canonical_skill, log_activity, update_mastery
from .code import enforce_code_quota
from .helpers import iso, public_test_results, serialize_problem, serialize_submission

router = APIRouter(prefix="/coding", tags=["coding"])


@router.get("/problems")
def list_problems(
    category: str | None = None,
    difficulty: str | None = None,
    week: int | None = Query(default=None, ge=1, le=8),
    search: str | None = None,
    solved: str | None = Query(default=None, pattern="^(solved|unsolved)$"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(CodingProblem).where(CodingProblem.is_published.is_(True))
    if category:
        stmt = stmt.where(CodingProblem.category == category)
    if difficulty:
        stmt = stmt.where(CodingProblem.difficulty == difficulty)
    if week:
        stmt = stmt.where(CodingProblem.week_number == week)
    if search:
        stmt = stmt.where(CodingProblem.title.ilike(f"%{search.strip()}%"))
    problems = db.execute(stmt.order_by(CodingProblem.order_index)).scalars().all()
    solved_ids = set(
        db.execute(
            select(CodingSubmission.problem_id)
            .where(CodingSubmission.user_id == user.id, CodingSubmission.status == "accepted")
            .distinct()
        ).scalars().all()
    )
    attempt_counts = dict(
        db.execute(
            select(CodingSubmission.problem_id, func.count(CodingSubmission.id))
            .where(CodingSubmission.user_id == user.id)
            .group_by(CodingSubmission.problem_id)
        ).all()
    )
    items = []
    for problem in problems:
        is_solved = problem.id in solved_ids
        if solved == "solved" and not is_solved:
            continue
        if solved == "unsolved" and is_solved:
            continue
        row = serialize_problem(problem)
        row.update(
            {
                "solved": is_solved,
                "attempts": int(attempt_counts.get(problem.id, 0)),
            }
        )
        items.append(row)
    categories = sorted({p.category for p in problems})
    return {
        "items": items,
        "total": len(items),
        "solved_count": sum(1 for item in items if item["solved"]),
        "categories": categories,
        "daily_problem": next((item for item in items if item["is_daily"]), items[0] if items else None),
    }


def _problem_or_404(db: Session, slug: str) -> CodingProblem:
    problem = db.execute(select(CodingProblem).where(CodingProblem.slug == slug)).scalar_one_or_none()
    if not problem or not problem.is_published:
        raise HTTPException(status_code=404, detail="Coding problem not found")
    return problem


@router.get("/problems/{slug}")
def problem_detail(slug: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    problem = _problem_or_404(db, slug)
    accepted = db.execute(
        select(CodingSubmission)
        .where(
            CodingSubmission.user_id == user.id,
            CodingSubmission.problem_id == problem.id,
            CodingSubmission.status == "accepted",
        )
        .order_by(CodingSubmission.created_at.desc())
    ).scalars().first()
    submissions = db.execute(
        select(CodingSubmission)
        .where(CodingSubmission.user_id == user.id, CodingSubmission.problem_id == problem.id)
        .order_by(CodingSubmission.created_at.desc())
        .limit(8)
    ).scalars().all()
    data = serialize_problem(problem, include_solution=bool(accepted) or user.role == "admin")
    data.update(
        {
            "solved": bool(accepted),
            "accepted_submission_id": accepted.id if accepted else None,
            "submissions": [serialize_submission(row, include_code=True) for row in submissions],
            "sample_test_count": len([case for case in (problem.test_cases or []) if not case.get("hidden", True)]),
        }
    )
    return data


@router.post("/problems/{slug}/run")
async def run_problem(
    slug: str,
    payload: RunCodeRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    problem = _problem_or_404(db, slug)
    enforce_code_quota(db, user)
    result = await execute_python(payload.code, payload.stdin, wall_limit=problem.time_limit_seconds)
    return {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "compile_output": result.compile_output,
        "status": result.status,
        "description": result.description,
        "time_seconds": result.time_seconds,
        "memory_kb": result.memory_kb,
        "provider": result.provider,
        "debug": result.debug,
        "succeeded": result.succeeded,
        "note": "Runs are not judged. Submit to test against every hidden case.",
    }


@router.post("/problems/{slug}/submit")
async def submit_problem(
    slug: str,
    payload: SubmitCodeRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    problem = _problem_or_404(db, slug)
    enforce_rate_limit(f"submit:{user.id}", 6, 60, "Slow down between submissions so you can actually read the feedback.")
    enforce_code_quota(db, user)
    results, execution, fatal = await judge_submission(problem, payload.code)
    if execution.status in {"service_unavailable", "service_busy"} and not results:
        raise HTTPException(status_code=503, detail=execution.stderr or "The execution service is unavailable")
    total = len(problem.test_cases or [])
    passed = sum(1 for row in results if row.get("passed"))
    all_passed = total > 0 and passed == total and not fatal
    status = "accepted" if all_passed else (
        "compile_error" if execution.status == "compile_error"
        else "runtime_error" if execution.status in {"runtime_error", "time_limit"}
        else "wrong_answer"
    )
    error = fatal or execution.stderr or execution.compile_output or None
    submission = CodingSubmission(
        user_id=user.id,
        problem_id=problem.id,
        code=payload.code,
        language="python",
        status=status,
        passed=passed,
        total=total,
        test_results=results,
        runtime_ms=int(execution.time_seconds * 1000) if execution.time_seconds else None,
        memory_kb=execution.memory_kb,
        error=error,
        source=payload.source[:30],
        execution_id=None,
    )
    db.add(submission)
    db.flush()
    for result in results:
        db.add(
            TestCaseResult(
                submission_id=submission.id,
                test_index=result.get("index", 0),
                passed=bool(result.get("passed")),
                input_data={"input": result.get("input")},
                expected=str(result.get("expected"))[:8000] if result.get("expected") is not None else None,
                actual=str(result.get("actual"))[:8000] if result.get("actual") is not None else None,
                runtime_ms=result.get("runtime_ms"),
                memory_kb=result.get("memory_kb"),
                error=(result.get("error") or "")[:4000] if result.get("error") else None,
                is_hidden=bool(result.get("hidden", True)),
            )
        )
    xp = 0
    if all_passed:
        xp = award_xp(
            db,
            user,
            problem.xp_reward,
            kind="problem",
            title=f"Solved: {problem.title}",
            ref_id=problem.id,
            detail=f"{passed}/{total} hidden tests passed",
            once=True,
        )
        update_mastery(db, user, problem.skill, True, problem.category)
        log_activity(
            db,
            user,
            kind="practice",
            title=f"Arena accepted: {problem.title}",
            detail=f"All {total} tests passed",
            xp=0,
            ref_id=submission.id,
            accuracy=1.0,
            meta={"problem_slug": problem.slug, "difficulty": problem.difficulty},
        )
    else:
        update_mastery(db, user, problem.skill, False, problem.category)
    db.commit()
    db.refresh(submission)
    response = serialize_submission(submission, include_code=True)
    response.update(
        {
            "xp_awarded": xp,
            "accepted": all_passed,
            "feedback": (
                "Accepted — every hidden test passed. Read the model solution and compare its reasoning with yours."
                if all_passed
                else (
                    fatal or f"{passed}/{total} tests passed. Read the failing case, form a hypothesis, and fix one thing at a time."
                )
            ),
            "debug": execution.debug,
            "solution": (
                {
                    "code": problem.solution_code,
                    "explanation": problem.solution_explanation,
                }
                if all_passed
                else None
            ),
        }
    )
    return response


@router.get("/submissions")
def submissions(
    limit: int = Query(default=20, ge=1, le=100),
    status: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(CodingSubmission).where(CodingSubmission.user_id == user.id)
    if status:
        stmt = stmt.where(CodingSubmission.status == status)
    rows = db.execute(stmt.order_by(CodingSubmission.created_at.desc()).limit(limit)).scalars().all()
    stats = db.execute(
        select(
            func.count(CodingSubmission.id),
            func.sum(case((CodingSubmission.status == "accepted", 1), else_=0)),
        ).where(CodingSubmission.user_id == user.id)
    ).first()
    return {
        "items": [serialize_submission(row, include_code=True) for row in rows],
        "total_submissions": int(stats[0] or 0) if stats else 0,
        "accepted_submissions": int(stats[1] or 0) if stats and stats[1] else 0,
    }


@router.get("/submissions/{submission_id}")
def submission_detail(submission_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    submission = db.get(CodingSubmission, submission_id)
    if not submission or submission.user_id != user.id:
        raise HTTPException(status_code=404, detail="Submission not found")
    data = serialize_submission(submission, include_code=True)
    data["created_at"] = iso(submission.created_at)
    return data
