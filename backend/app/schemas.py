from datetime import date, datetime, timezone
from typing import Any

from pydantic import BaseModel, EmailStr, Field, field_validator


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def today_utc() -> date:
    return datetime.now(timezone.utc).date()


def week_number_for_day(day: int) -> int:
    if day <= 6:
        return 1
    if day <= 12:
        return 2
    if day <= 18:
        return 3
    if day <= 24:
        return 4
    if day <= 30:
        return 5
    if day <= 36:
        return 6
    if day <= 42:
        return 7
    return 8


def level_from_xp(xp: int) -> dict:
    level = 1
    remaining = max(0, xp)
    step = 200
    while remaining >= step:
        remaining -= step
        level += 1
        step += 100
    previous_total = sum(200 + 100 * i for i in range(level - 1))
    next_total = previous_total + step
    return {
        "level": level,
        "level_title": ["Explorer", "Apprentice", "Builder", "Engineer", "Senior Builder", "AI Engineer", "Architect"][min(level - 1, 6)],
        "xp": xp,
        "xp_into_level": remaining,
        "xp_for_next": step,
        "next_level_xp": next_total,
        "progress": round(remaining / step * 100, 1) if step else 0,
    }


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=80)
    timezone: str = Field(default="Asia/Kolkata", max_length=64)

    @field_validator("password")
    @classmethod
    def password_strength(cls, value: str) -> str:
        if not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
            raise ValueError("Password must include at least one letter and one number")
        return value


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=80)
    target_role: str | None = Field(default=None, max_length=80)
    daily_minutes: int | None = Field(default=None, ge=15, le=600)
    weekly_goal_hours: float | None = Field(default=None, ge=2, le=40)
    timezone: str | None = Field(default=None, max_length=64)
    preferences: dict[str, Any] | None = None


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)


# ---------------------------------------------------------------------------
# Learning
# ---------------------------------------------------------------------------


class AnswerRequest(BaseModel):
    question_id: int
    answer: Any
    context: str = "lesson"


class HeartbeatRequest(BaseModel):
    seconds: int = Field(ge=0, le=120)
    section: str | None = Field(default=None, max_length=120)
    progress_pct: int | None = Field(default=None, ge=0, le=100)


class DailySubmitRequest(BaseModel):
    answers: list[dict[str, Any]]
    time_taken_seconds: int = Field(default=0, ge=0, le=14400)


class WeeklySubmitRequest(BaseModel):
    answers: list[dict[str, Any]]
    coding_submission_id: int | None = None
    time_taken_seconds: int = Field(default=0, ge=0, le=14400)


# ---------------------------------------------------------------------------
# Code
# ---------------------------------------------------------------------------


class RunCodeRequest(BaseModel):
    code: str = Field(min_length=1, max_length=20000)
    stdin: str = Field(default="", max_length=4000)
    language: str = "python"
    lesson_day: int | None = None
    problem_slug: str | None = None

    @field_validator("language")
    @classmethod
    def only_python(cls, value: str) -> str:
        if value.lower() not in {"python", "python3"}:
            raise ValueError("Only Python execution is supported")
        return "python"


class SubmitCodeRequest(BaseModel):
    code: str = Field(min_length=1, max_length=20000)
    source: str = "arena"


class DebugRequest(BaseModel):
    code: str = Field(min_length=1, max_length=20000)
    error: str = Field(default="", max_length=8000)
    stdin: str = ""
    problem_slug: str | None = None


class SaveSnippetRequest(BaseModel):
    title: str = Field(default="Untitled snippet", max_length=160)
    code: str = Field(min_length=1, max_length=20000)
    lesson_day: int | None = None
    problem_slug: str | None = None


# ---------------------------------------------------------------------------
# AI mentor
# ---------------------------------------------------------------------------


class ConversationCreate(BaseModel):
    kind: str = Field(default="mentor", pattern="^(mentor|interview|debug)$")
    lesson_day: int | None = None
    interview_track: str | None = None
    title: str | None = Field(default=None, max_length=200)


class MentorMessageRequest(BaseModel):
    content: str = Field(min_length=1, max_length=6000)
    mode: str = Field(default="beginner", pattern="^(beginner|technical|analogy|visual|interview|hint|debug)$")


class MentorHintRequest(BaseModel):
    lesson_day: int | None = None
    question_id: int | None = None
    code: str | None = None
    error: str | None = None


class InterviewAnswerRequest(BaseModel):
    content: str = Field(min_length=1, max_length=6000)
    finish: bool = False


# ---------------------------------------------------------------------------
# Projects
# ---------------------------------------------------------------------------


class ProjectUpdateRequest(BaseModel):
    completed_milestones: list[int] | None = None
    repo_url: str | None = Field(default=None, max_length=400)
    demo_url: str | None = Field(default=None, max_length=400)
    notes: str | None = Field(default=None, max_length=4000)


class ProjectSubmitRequest(BaseModel):
    repo_url: str = Field(min_length=8, max_length=400)
    demo_url: str | None = Field(default=None, max_length=400)
    notes: str = Field(default="", max_length=4000)


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------


class LessonUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    summary: str | None = None
    goal: str | None = None
    objectives: list[str] | None = None
    skills: list[str] | None = None
    is_published: bool | None = None


class SectionUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    body: str | None = None
    code: str | None = None
    output: str | None = None


class QuestionCreate(BaseModel):
    lesson_day: int
    kind: str = "mcq"
    prompt: str
    options: list[str] = []
    answer: dict[str, Any]
    explanation: str = ""
    misconception: str = ""
    concept: str = "General"
    skill: str = "Python"
    difficulty: str = "easy"
    anchor_order: int = 0


class QuestionUpdate(BaseModel):
    prompt: str | None = None
    options: list[str] | None = None
    answer: dict[str, Any] | None = None
    explanation: str | None = None
    misconception: str | None = None
    concept: str | None = None
    skill: str | None = None
    difficulty: str | None = None


class ProblemCreate(BaseModel):
    slug: str = Field(pattern="^[a-z0-9-]+$", max_length=120)
    title: str
    category: str = "Python fundamentals"
    difficulty: str = "beginner"
    statement: str
    input_format: str = ""
    output_format: str = ""
    constraints: str = ""
    examples: list[dict[str, Any]] = []
    starter_code: str = ""
    solution_code: str = ""
    solution_explanation: str = ""
    hints: list[str] = []
    test_cases: list[dict[str, Any]] = []
    mode: str = "function"
    function_name: str = "solve"
    skill: str = "Python"
    week_number: int | None = None
    xp_reward: int = 15
    is_practice: bool = False
    is_daily: bool = False
    is_published: bool = True


class ProblemUpdate(BaseModel):
    title: str | None = None
    category: str | None = None
    difficulty: str | None = None
    statement: str | None = None
    input_format: str | None = None
    output_format: str | None = None
    constraints: str | None = None
    examples: list[dict[str, Any]] | None = None
    starter_code: str | None = None
    solution_code: str | None = None
    solution_explanation: str | None = None
    hints: list[str] | None = None
    test_cases: list[dict[str, Any]] | None = None
    xp_reward: int | None = None
    is_published: bool | None = None
    is_daily: bool | None = None


class UserAccessUpdate(BaseModel):
    is_active: bool


class AdminUserUpdate(BaseModel):
    is_active: bool | None = None
    role: str | None = Field(default=None, pattern="^(student|admin)$")
    display_name: str | None = Field(default=None, min_length=1, max_length=80)


class AssessmentUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    description: str | None = None
    duration_minutes: int | None = Field(default=None, ge=5, le=180)
    pass_threshold: float | None = Field(default=None, ge=0.1, le=1.0)
    is_published: bool | None = None


class ProjectAdminUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    subtitle: str | None = Field(default=None, max_length=240)
    description: str | None = None
    xp_reward: int | None = Field(default=None, ge=0, le=5000)
    requirements: list[str] | None = None
    milestones: list[dict[str, Any]] | None = None

