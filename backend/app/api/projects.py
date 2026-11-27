from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import Project, ProjectProgress, User, utcnow
from ..schemas import ProjectSubmitRequest, ProjectUpdateRequest
from ..services.gamification import evaluate_achievements
from ..services.progress import award_xp, log_activity
from .helpers import serialize_project

router = APIRouter(prefix="/projects", tags=["projects"])


def _progress(db: Session, user_id: int, project_id: int) -> ProjectProgress | None:
    return db.execute(
        select(ProjectProgress).where(
            ProjectProgress.user_id == user_id, ProjectProgress.project_id == project_id
        )
    ).scalar_one_or_none()


def _project_or_404(db: Session, slug: str) -> Project:
    project = db.execute(select(Project).where(Project.slug == slug)).scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


def _maybe_complete(db: Session, user: User, project: Project, progress: ProjectProgress) -> tuple[int, list]:
    milestones = project.milestones or []
    done = set(progress.completed_milestones or [])
    if milestones and len(done) >= len(milestones):
        progress.status = "completed"
        progress.completed_at = progress.completed_at or utcnow()
        xp = award_xp(
            db,
            user,
            project.xp_reward,
            kind="project",
            title=f"Project complete: {project.title}",
            ref_id=project.id,
            detail="All milestones finished",
            once=True,
        )
        if xp:
            log_activity(
                db,
                user,
                kind="project",
                title=f"Shipped {project.title}",
                detail=project.subtitle,
                xp=0,
                ref_id=project.id,
                meta={"slug": project.slug, "capstone": project.is_capstone},
            )
        return xp, evaluate_achievements(db, user)
    if progress.status != "completed":
        progress.status = "in_progress"
    return 0, []


@router.get("")
def list_projects(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    projects = db.execute(select(Project).order_by(Project.order_index)).scalars().all()
    progress_rows = {
        row.project_id: row
        for row in db.execute(select(ProjectProgress).where(ProjectProgress.user_id == user.id)).scalars().all()
    }
    items = [serialize_project(project, progress_rows.get(project.id)) for project in projects]
    completed = sum(1 for item in items if item["progress"]["status"] == "completed")
    started = sum(1 for item in items if item["progress"]["status"] != "not_started")
    return {
        "items": items,
        "total": len(items),
        "completed": completed,
        "in_progress": started - completed,
        "capstone": next((item for item in items if item["is_capstone"]), None),
    }


@router.get("/{slug}")
def project_detail(slug: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = _project_or_404(db, slug)
    return serialize_project(project, _progress(db, user.id, project.id))


@router.patch("/{slug}")
def update_project(
    slug: str,
    payload: ProjectUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _project_or_404(db, slug)
    progress = _progress(db, user.id, project.id)
    if progress is None:
        progress = ProjectProgress(user_id=user.id, project_id=project.id, completed_milestones=[])
        db.add(progress)
        db.flush()
    data = payload.model_dump(exclude_unset=True)
    if "completed_milestones" in data and data["completed_milestones"] is not None:
        milestones = project.milestones or []
        valid = sorted({int(index) for index in data["completed_milestones"] if 0 <= int(index) < len(milestones)})
        progress.completed_milestones = valid
    for field in ("repo_url", "demo_url", "notes"):
        if field in data:
            setattr(progress, field, data[field])
    xp, newly = _maybe_complete(db, user, project, progress)
    db.commit()
    db.refresh(progress)
    result = serialize_project(project, progress)
    result.update(
        {
            "xp_awarded": xp,
            "new_achievements": [
                {"slug": ua.achievement.slug, "title": ua.achievement.title, "tier": ua.achievement.tier}
                for ua in newly
            ],
        }
    )
    return result


@router.post("/{slug}/submit")
def submit_project(
    slug: str,
    payload: ProjectSubmitRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _project_or_404(db, slug)
    progress = _progress(db, user.id, project.id)
    if progress is None:
        progress = ProjectProgress(user_id=user.id, project_id=project.id, completed_milestones=[])
        db.add(progress)
        db.flush()
    milestones = project.milestones or []
    if len(set(progress.completed_milestones or [])) < len(milestones):
        raise HTTPException(
            status_code=400,
            detail=f"Complete all {len(milestones)} milestones before submitting this project for review.",
        )
    if not payload.repo_url.startswith("https://") and not payload.repo_url.startswith("http://"):
        raise HTTPException(status_code=422, detail="Repository URL must start with http:// or https://")
    progress.repo_url = payload.repo_url
    progress.demo_url = payload.demo_url
    progress.notes = payload.notes
    progress.status = "completed"
    progress.completed_at = progress.completed_at or utcnow()
    progress.feedback = (
        "Submitted for mentor review. Your repository, milestone evidence and notes were recorded. "
        "A reviewer can compare the project against the rubric and leave feedback here."
    )
    xp = award_xp(
        db,
        user,
        project.xp_reward,
        kind="project",
        title=f"Submitted project: {project.title}",
        ref_id=project.id,
        detail=payload.repo_url,
        once=True,
    )
    newly = evaluate_achievements(db, user)
    db.commit()
    result = serialize_project(project, progress)
    result.update(
        {
            "xp_awarded": xp,
            "new_achievements": [
                {"slug": ua.achievement.slug, "title": ua.achievement.title, "tier": ua.achievement.tier}
                for ua in newly
            ],
            "message": "Project submitted. It now appears as completed in your portfolio.",
        }
    )
    return result
