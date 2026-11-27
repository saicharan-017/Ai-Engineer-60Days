from __future__ import annotations

import logging
import secrets
from datetime import datetime, timezone
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import enforce_rate_limit, get_current_user
from ..models import LearningProgress, QuestionAttempt, QuizAttempt, User, UserProfile, utcnow
from ..schemas import LoginRequest, PasswordChange, ProfileUpdate, RegisterRequest
from ..security import create_access_token, hash_password, verify_password
from ..services.progress import (
    completed_days,
    course_completion,
    get_profile,
    refresh_streak,
)
from .helpers import iso, profile_payload

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger("ai_engineer_60.auth")
OAUTH_STATE_COOKIE = "ae60_oauth_state"


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.cookie_name,
        value=token,
        max_age=settings.access_token_minutes * 60,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        path="/",
    )


def _clear_oauth_state(response: Response) -> None:
    response.delete_cookie(
        key=OAUTH_STATE_COOKIE,
        path="/",
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
    )


def _login_payload(db: Session, user: User) -> dict:
    profile = get_profile(db, user)
    done = completed_days(db, user.id)
    total_questions = db.execute(
        select(QuestionAttempt).where(QuestionAttempt.user_id == user.id)
    ).scalars().all()
    quizzes = db.execute(
        select(QuizAttempt).where(QuizAttempt.user_id == user.id, QuizAttempt.completed_at.is_not(None))
    ).scalars().all()
    accuracy = (
        round(sum(1 for a in total_questions if a.is_correct) / len(total_questions) * 100)
        if total_questions
        else 0
    )
    return {
        "user": profile_payload(user, profile),
        "summary": {
            "lessons_completed": len(done),
            "completion_pct": course_completion(db, user.id),
            "questions_answered": len(total_questions),
            "question_accuracy": accuracy,
            "assessments_taken": len(quizzes),
        },
    }


@router.get("/providers")
def auth_providers() -> dict:
    return {"password": True, "google": settings.google_configured}


@router.get("/google/start")
def google_start() -> RedirectResponse:
    if not settings.google_configured:
        raise HTTPException(status_code=404, detail="Google sign-in is not configured for this deployment")
    state = secrets.token_urlsafe(32)
    query = urlencode(
        {
            "client_id": settings.google_client_id,
            "redirect_uri": settings.google_redirect_url,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "access_type": "online",
            "prompt": "select_account",
        }
    )
    response = RedirectResponse(f"https://accounts.google.com/o/oauth2/v2/auth?{query}", status_code=302)
    response.set_cookie(
        key=OAUTH_STATE_COOKIE,
        value=state,
        max_age=600,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        path="/",
    )
    return response


@router.get("/google/callback")
async def google_callback(
    request: Request,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    db: Session = Depends(get_db),
) -> RedirectResponse:
    frontend = settings.app_base_url.rstrip("/")
    if error or not code:
        response = RedirectResponse(f"{frontend}/login?error=google_denied", status_code=302)
        _clear_oauth_state(response)
        return response

    expected_state = request.cookies.get(OAUTH_STATE_COOKIE)
    if not expected_state or not state or not secrets.compare_digest(expected_state, state):
        raise HTTPException(status_code=400, detail="Google sign-in state did not match. Please try again.")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            token_response = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": code,
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "redirect_uri": settings.google_redirect_url,
                    "grant_type": "authorization_code",
                },
            )
            token_response.raise_for_status()
            id_token = token_response.json().get("id_token")
            if not id_token:
                raise ValueError("Google did not return an ID token")
            info_response = await client.get(
                "https://oauth2.googleapis.com/tokeninfo", params={"id_token": id_token}
            )
            info_response.raise_for_status()
            info = info_response.json()
    except Exception as exc:  # pragma: no cover - network dependent
        logger.warning("Google OAuth exchange failed: %s", exc)
        response = RedirectResponse(f"{frontend}/login?error=google_unavailable", status_code=302)
        _clear_oauth_state(response)
        return response

    issuer = str(info.get("iss", "")).rstrip("/")
    if info.get("aud") != settings.google_client_id or issuer not in {
        "https://accounts.google.com",
        "accounts.google.com",
    }:
        raise HTTPException(status_code=401, detail="Google identity was issued for another application")
    if str(info.get("email_verified", "")).lower() != "true" or not info.get("email"):
        raise HTTPException(status_code=403, detail="A verified Google email is required to sign in")

    email = str(info["email"]).lower().strip()
    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if user is None:
        role = "admin" if email in settings.admin_email_list else "student"
        user = User(
            email=email,
            password_hash=hash_password(secrets.token_urlsafe(48)),
            role=role,
            is_active=True,
            email_verified=True,
            last_login_at=utcnow(),
        )
        db.add(user)
        db.flush()
        name = str(info.get("name") or email.split("@")[0])[:80]
        db.add(
            UserProfile(
                user_id=user.id,
                display_name=name,
                target_role="AI Engineer",
                daily_minutes=120,
                weekly_goal_hours=10.0,
                timezone="Asia/Kolkata",
                onboarding_completed=True,
                preferences={"theme": "midnight", "reminders": True, "auth_provider": "google"},
            )
        )
    else:
        if not user.is_active:
            raise HTTPException(status_code=403, detail="This account has been disabled. Contact an administrator.")
        if email in settings.admin_email_list:
            user.role = "admin"
        user.email_verified = True
        user.last_login_at = utcnow()
        profile = get_profile(db, user)
        preferences = dict(profile.preferences or {})
        if preferences.get("auth_provider") != "google":
            preferences["auth_provider"] = "google"
            profile.preferences = preferences
        profile.last_active_date = utcnow().date()
    db.commit()

    token, _ = create_access_token(user.id, user.role)
    response = RedirectResponse(f"{frontend}/dashboard?auth=google", status_code=302)
    _set_session_cookie(response, token)
    _clear_oauth_state(response)
    return response


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    enforce_rate_limit(f"register:{request.client.host if request.client else 'unknown'}", 8, 3600, "Too many sign-up attempts. Try again in an hour.")
    email = payload.email.lower().strip()
    existing = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists. Sign in instead.")
    user = User(
        email=email,
        password_hash=hash_password(payload.password),
        role="student",
        is_active=True,
        email_verified=not settings.require_email_verification,
        last_login_at=utcnow(),
    )
    db.add(user)
    db.flush()
    db.add(
        UserProfile(
            user_id=user.id,
            display_name=payload.display_name.strip(),
            target_role="AI Engineer",
            daily_minutes=120,
            weekly_goal_hours=10.0,
            timezone=payload.timezone,
            onboarding_completed=True,
            preferences={"theme": "midnight", "reminders": True},
        )
    )
    db.commit()
    db.refresh(user)
    token, _ = create_access_token(user.id, user.role)
    _set_session_cookie(response, token)
    return _login_payload(db, user)


@router.post("/login")
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    ip = request.client.host if request.client else "unknown"
    enforce_rate_limit(f"login:{ip}", 15, 300, "Too many sign-in attempts. Wait a few minutes and try again.")
    email = payload.email.lower().strip()
    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    # Always perform a hash comparison to reduce account-enumeration timing signals.
    dummy_hash = "$argon2id$v=19$m=65536,t=2,p=2$c29tZXNhbHRzb21lc2FsdA$Wl4r0tEwE3b5G4D6Kx5I9v8mH1zB8oQr3lQ7jK8z9pM"
    valid = verify_password(payload.password, user.password_hash if user else dummy_hash)
    if not user or not valid:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="This account has been disabled. Contact an administrator.")
    user.last_login_at = utcnow()
    profile = get_profile(db, user)
    profile.last_active_date = utcnow().date()
    db.commit()
    token, _ = create_access_token(user.id, user.role)
    _set_session_cookie(response, token)
    return _login_payload(db, user)


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(settings.cookie_name, path="/", samesite=settings.cookie_samesite)
    return {"ok": True}


@router.get("/me")
def me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.refresh(user)
    return _login_payload(db, user)


@router.patch("/profile")
def update_profile(
    payload: ProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_profile(db, user)
    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        if field == "preferences" and value is not None:
            merged = dict(profile.preferences or {})
            merged.update(value)
            profile.preferences = merged
        elif value is not None:
            setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return _login_payload(db, user)


@router.post("/password")
def change_password(
    payload: PasswordChange,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Your current password is incorrect")
    if not any(c.isalpha() for c in payload.new_password) or not any(c.isdigit() for c in payload.new_password):
        raise HTTPException(status_code=422, detail="The new password must include at least one letter and one number")
    if verify_password(payload.new_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Choose a password different from your current one")
    user.password_hash = hash_password(payload.new_password)
    user.updated_at = utcnow()
    db.commit()
    return {"ok": True, "message": "Password updated. Your existing sessions remain valid."}


@router.get("/session")
def session_state(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_profile(db, user)
    refresh_streak(db, user)
    db.commit()
    return {
        "authenticated": True,
        "user_id": user.id,
        "role": user.role,
        "display_name": profile.display_name,
        "level": profile_payload(user, profile)["level"],
        "issued_at": datetime.now(timezone.utc).isoformat(),
    }
