from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import LearningActivity, User
from ..services.gamification import achievements_payload
from ..services.progress import get_profile
from ..schemas import level_from_xp
from .helpers import iso

router = APIRouter(prefix="/achievements", tags=["achievements"])


@router.get("")
def list_achievements(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    payload = achievements_payload(db, user)
    profile = get_profile(db, user)
    recent = db.execute(
        select(LearningActivity)
        .where(LearningActivity.user_id == user.id, LearningActivity.kind == "achievement")
        .order_by(LearningActivity.occurred_at.desc())
        .limit(8)
    ).scalars().all()
    payload["xp"] = profile.xp
    payload["level"] = level_from_xp(profile.xp)
    payload["recent"] = [
        {
            "title": activity.title,
            "detail": activity.detail,
            "xp": activity.xp,
            "occurred_at": iso(activity.occurred_at),
        }
        for activity in recent
    ]
    return payload
