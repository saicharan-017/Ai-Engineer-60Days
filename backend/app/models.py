"""SQLAlchemy models for AI Engineer 60.

Every learner-owned table carries a user_id foreign key with an index so that
per-user data isolation can be enforced in every query.
"""
from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


# ---------------------------------------------------------------------------
# Identity
# ---------------------------------------------------------------------------


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="student")
    is_active = Column(Boolean, nullable=False, default=True)
    email_verified = Column(Boolean, nullable=False, default=False)
    verification_token = Column(String(64), unique=True, nullable=True)
    last_login_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    display_name = Column(String(80), nullable=False, default="AI Engineer")
    target_role = Column(String(80), nullable=False, default="AI Engineer")
    daily_minutes = Column(Integer, nullable=False, default=120)
    weekly_goal_hours = Column(Float, nullable=False, default=10.0)
    timezone = Column(String(64), nullable=False, default="Asia/Kolkata")
    start_date = Column(Date, nullable=True)
    xp = Column(Integer, nullable=False, default=0)
    streak = Column(Integer, nullable=False, default=0)
    longest_streak = Column(Integer, nullable=False, default=0)
    last_active_date = Column(Date, nullable=True)
    onboarding_completed = Column(Boolean, nullable=False, default=False)
    preferences = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="profile")


# ---------------------------------------------------------------------------
# Curriculum
# ---------------------------------------------------------------------------


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    title = Column(String(160), nullable=False)
    description = Column(Text, nullable=False, default="")
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_days = Column(Integer, nullable=False, default=45)
    planned_hours = Column(Integer, nullable=False, default=90)
    is_published = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)

    modules = relationship("Module", back_populates="course", cascade="all, delete-orphan", order_by="Module.week_number")


class Module(Base):
    __tablename__ = "modules"

    id = Column(Integer, primary_key=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    week_number = Column(Integer, nullable=False)
    title = Column(String(160), nullable=False)
    summary = Column(Text, nullable=False, default="")
    objectives = Column(JSON, nullable=False, default=list)
    order_index = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=utcnow)

    __table_args__ = (UniqueConstraint("course_id", "week_number", name="uq_module_course_week"),)

    course = relationship("Course", back_populates="modules")
    lessons = relationship("Lesson", back_populates="module", cascade="all, delete-orphan", order_by="Lesson.day_number")


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True)
    module_id = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False, index=True)
    day_number = Column(Integer, unique=True, nullable=False, index=True)
    study_date = Column(Date, nullable=False)
    title = Column(String(200), nullable=False)
    summary = Column(Text, nullable=False, default="")
    goal = Column(Text, nullable=False, default="")
    objectives = Column(JSON, nullable=False, default=list)
    skills = Column(JSON, nullable=False, default=list)
    estimated_minutes = Column(Integer, nullable=False, default=120)
    is_published = Column(Boolean, nullable=False, default=True)
    content_version = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    module = relationship("Module", back_populates="lessons")
    sections = relationship("LessonSection", back_populates="lesson", cascade="all, delete-orphan", order_by="LessonSection.order_index")
    questions = relationship("LessonQuestion", back_populates="lesson", cascade="all, delete-orphan", order_by="LessonQuestion.order_index")


class LessonSection(Base):
    __tablename__ = "lesson_sections"

    id = Column(Integer, primary_key=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False, index=True)
    kind = Column(String(40), nullable=False, default="concept")
    title = Column(String(200), nullable=False)
    body = Column(Text, nullable=False, default="")
    code = Column(Text, nullable=True)
    output = Column(Text, nullable=True)
    language = Column(String(30), nullable=False, default="python")
    order_index = Column(Integer, nullable=False, default=0)
    est_minutes = Column(Integer, nullable=False, default=8)
    created_at = Column(DateTime, nullable=False, default=utcnow)

    lesson = relationship("Lesson", back_populates="sections")


class LessonQuestion(Base):
    __tablename__ = "lesson_questions"

    id = Column(Integer, primary_key=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False, index=True)
    kind = Column(String(40), nullable=False, default="mcq")
    prompt = Column(Text, nullable=False)
    options = Column(JSON, nullable=False, default=list)
    answer = Column(JSON, nullable=False, default=dict)
    explanation = Column(Text, nullable=False, default="")
    misconception = Column(Text, nullable=False, default="")
    concept = Column(String(80), nullable=False, default="")
    skill = Column(String(80), nullable=False, default="Python")
    difficulty = Column(String(20), nullable=False, default="easy")
    anchor_order = Column(Integer, nullable=False, default=0)
    order_index = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=utcnow)

    lesson = relationship("Lesson", back_populates="questions")


# ---------------------------------------------------------------------------
# Learner progress
# ---------------------------------------------------------------------------


class LearningProgress(Base):
    __tablename__ = "learning_progress"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(20), nullable=False, default="in_progress")
    progress_pct = Column(Integer, nullable=False, default=0)
    time_spent_seconds = Column(Integer, nullable=False, default=0)
    last_section = Column(String(120), nullable=True)
    started_at = Column(DateTime, nullable=False, default=utcnow)
    last_viewed_at = Column(DateTime, nullable=False, default=utcnow)
    completed_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    __table_args__ = (
        UniqueConstraint("user_id", "lesson_id", name="uq_progress_user_lesson"),
        Index("ix_progress_user_status", "user_id", "status"),
    )

    lesson = relationship("Lesson")


class QuestionAttempt(Base):
    __tablename__ = "question_attempts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("lesson_questions.id", ondelete="CASCADE"), nullable=False, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False, index=True)
    context = Column(String(30), nullable=False, default="lesson")
    answer = Column(JSON, nullable=False, default=dict)
    is_correct = Column(Boolean, nullable=False, default=False)
    concept = Column(String(80), nullable=False, default="")
    created_at = Column(DateTime, nullable=False, default=utcnow)

    __table_args__ = (Index("ix_qattempt_user_concept", "user_id", "concept"),)

    question = relationship("LessonQuestion")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id", ondelete="SET NULL"), nullable=True, index=True)
    conversation_id = Column(Integer, ForeignKey("ai_mentor_conversations.id", ondelete="SET NULL"), nullable=True)
    kind = Column(String(30), nullable=False, default="daily")
    title = Column(String(200), nullable=False, default="")
    score = Column(Float, nullable=False, default=0)
    max_score = Column(Float, nullable=False, default=0)
    accuracy = Column(Float, nullable=False, default=0)
    passed = Column(Boolean, nullable=False, default=False)
    answers = Column(JSON, nullable=False, default=list)
    weak_topics = Column(JSON, nullable=False, default=list)
    feedback = Column(Text, nullable=False, default="")
    time_taken_seconds = Column(Integer, nullable=False, default=0)
    started_at = Column(DateTime, nullable=False, default=utcnow)
    completed_at = Column(DateTime, nullable=True)

    __table_args__ = (Index("ix_quiz_user_kind", "user_id", "kind"),)

    lesson = relationship("Lesson")
    assessment = relationship("Assessment")


# ---------------------------------------------------------------------------
# Assessments
# ---------------------------------------------------------------------------


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    kind = Column(String(30), nullable=False, default="weekly")
    week_number = Column(Integer, nullable=True, index=True)
    day_number = Column(Integer, nullable=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False, default="")
    duration_minutes = Column(Integer, nullable=False, default=25)
    pass_threshold = Column(Float, nullable=False, default=0.75)
    coding_problem_id = Column(Integer, ForeignKey("coding_problems.id", ondelete="SET NULL"), nullable=True)
    is_published = Column(Boolean, nullable=False, default=True)
    config = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime, nullable=False, default=utcnow)

    questions = relationship("AssessmentQuestion", back_populates="assessment", cascade="all, delete-orphan", order_by="AssessmentQuestion.order_index")
    coding_problem = relationship("CodingProblem")


class AssessmentQuestion(Base):
    __tablename__ = "assessment_questions"

    id = Column(Integer, primary_key=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    source_question_id = Column(Integer, ForeignKey("lesson_questions.id", ondelete="SET NULL"), nullable=True)
    kind = Column(String(40), nullable=False, default="mcq")
    prompt = Column(Text, nullable=False)
    options = Column(JSON, nullable=False, default=list)
    answer = Column(JSON, nullable=False, default=dict)
    explanation = Column(Text, nullable=False, default="")
    misconception = Column(Text, nullable=False, default="")
    concept = Column(String(80), nullable=False, default="")
    skill = Column(String(80), nullable=False, default="Python")
    difficulty = Column(String(20), nullable=False, default="easy")
    points = Column(Float, nullable=False, default=1.0)
    order_index = Column(Integer, nullable=False, default=0)

    assessment = relationship("Assessment", back_populates="questions")


# ---------------------------------------------------------------------------
# Coding practice
# ---------------------------------------------------------------------------


class CodingProblem(Base):
    __tablename__ = "coding_problems"

    id = Column(Integer, primary_key=True)
    slug = Column(String(120), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    category = Column(String(60), nullable=False, index=True)
    difficulty = Column(String(20), nullable=False, default="beginner", index=True)
    statement = Column(Text, nullable=False)
    input_format = Column(Text, nullable=False, default="")
    output_format = Column(Text, nullable=False, default="")
    constraints = Column(Text, nullable=False, default="")
    examples = Column(JSON, nullable=False, default=list)
    starter_code = Column(Text, nullable=False, default="")
    solution_code = Column(Text, nullable=False, default="")
    solution_explanation = Column(Text, nullable=False, default="")
    hints = Column(JSON, nullable=False, default=list)
    test_cases = Column(JSON, nullable=False, default=list)
    mode = Column(String(20), nullable=False, default="function")
    function_name = Column(String(60), nullable=False, default="solve")
    time_limit_seconds = Column(Integer, nullable=False, default=10)
    memory_limit_kb = Column(Integer, nullable=False, default=128000)
    skill = Column(String(80), nullable=False, default="Python")
    week_number = Column(Integer, nullable=True)
    xp_reward = Column(Integer, nullable=False, default=15)
    is_daily = Column(Boolean, nullable=False, default=False)
    is_practice = Column(Boolean, nullable=False, default=False)
    is_published = Column(Boolean, nullable=False, default=True)
    order_index = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=utcnow)

    submissions = relationship("CodingSubmission", back_populates="problem", cascade="all, delete-orphan")


class CodingSubmission(Base):
    __tablename__ = "coding_submissions"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    problem_id = Column(Integer, ForeignKey("coding_problems.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(Text, nullable=False)
    language = Column(String(30), nullable=False, default="python")
    status = Column(String(30), nullable=False, default="pending")
    passed = Column(Integer, nullable=False, default=0)
    total = Column(Integer, nullable=False, default=0)
    test_results = Column(JSON, nullable=False, default=list)
    runtime_ms = Column(Integer, nullable=True)
    memory_kb = Column(Integer, nullable=True)
    error = Column(Text, nullable=True)
    source = Column(String(30), nullable=False, default="arena")
    execution_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow, index=True)

    __table_args__ = (Index("ix_submission_user_problem", "user_id", "problem_id"),)

    problem = relationship("CodingProblem", back_populates="submissions")


class TestCaseResult(Base):
    __tablename__ = "test_case_results"

    id = Column(Integer, primary_key=True)
    submission_id = Column(Integer, ForeignKey("coding_submissions.id", ondelete="CASCADE"), nullable=False, index=True)
    test_index = Column(Integer, nullable=False, default=0)
    passed = Column(Boolean, nullable=False, default=False)
    input_data = Column(JSON, nullable=True)
    expected = Column(Text, nullable=True)
    actual = Column(Text, nullable=True)
    runtime_ms = Column(Integer, nullable=True)
    memory_kb = Column(Integer, nullable=True)
    error = Column(Text, nullable=True)
    is_hidden = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)

    submission = relationship("CodingSubmission")


class CodeSnippet(Base):
    __tablename__ = "code_snippets"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True)
    problem_id = Column(Integer, ForeignKey("coding_problems.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(160), nullable=False, default="Untitled snippet")
    code = Column(Text, nullable=False, default="")
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    __table_args__ = (Index("ix_snippet_user", "user_id"),)


# ---------------------------------------------------------------------------
# Projects
# ---------------------------------------------------------------------------


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    subtitle = Column(String(240), nullable=False, default="")
    description = Column(Text, nullable=False, default="")
    level = Column(String(30), nullable=False, default="beginner")
    week_number = Column(Integer, nullable=False, default=3)
    skills = Column(JSON, nullable=False, default=list)
    requirements = Column(JSON, nullable=False, default=list)
    architecture = Column(Text, nullable=False, default="")
    milestones = Column(JSON, nullable=False, default=list)
    resources = Column(JSON, nullable=False, default=list)
    xp_reward = Column(Integer, nullable=False, default=100)
    order_index = Column(Integer, nullable=False, default=0)
    is_capstone = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=utcnow)


class ProjectProgress(Base):
    __tablename__ = "project_progress"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(30), nullable=False, default="in_progress")
    completed_milestones = Column(JSON, nullable=False, default=list)
    repo_url = Column(String(400), nullable=True)
    demo_url = Column(String(400), nullable=True)
    notes = Column(Text, nullable=True)
    score = Column(Float, nullable=True)
    feedback = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=False, default=utcnow)
    completed_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    __table_args__ = (UniqueConstraint("user_id", "project_id", name="uq_project_user"),)

    project = relationship("Project")


# ---------------------------------------------------------------------------
# Gamification
# ---------------------------------------------------------------------------


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    title = Column(String(120), nullable=False)
    description = Column(Text, nullable=False)
    icon = Column(String(40), nullable=False, default="award")
    tier = Column(String(20), nullable=False, default="bronze")
    xp_reward = Column(Integer, nullable=False, default=25)
    criteria = Column(JSON, nullable=False, default=dict)
    order_index = Column(Integer, nullable=False, default=0)


class UserAchievement(Base):
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    achievement_id = Column(Integer, ForeignKey("achievements.id", ondelete="CASCADE"), nullable=False, index=True)
    earned_at = Column(DateTime, nullable=False, default=utcnow)

    __table_args__ = (UniqueConstraint("user_id", "achievement_id", name="uq_user_achievement"),)

    achievement = relationship("Achievement")


class LearningActivity(Base):
    __tablename__ = "learning_activity"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    kind = Column(String(40), nullable=False, default="study")
    ref_id = Column(Integer, nullable=True)
    title = Column(String(240), nullable=False, default="")
    detail = Column(Text, nullable=False, default="")
    minutes = Column(Integer, nullable=False, default=0)
    xp = Column(Integer, nullable=False, default=0)
    accuracy = Column(Float, nullable=True)
    meta = Column(JSON, nullable=False, default=dict)
    activity_date = Column(Date, nullable=False, index=True)
    occurred_at = Column(DateTime, nullable=False, default=utcnow, index=True)

    __table_args__ = (Index("ix_activity_user_date", "user_id", "activity_date"),)


class SkillMastery(Base):
    __tablename__ = "skill_mastery"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    skill = Column(String(80), nullable=False)
    mastery = Column(Float, nullable=False, default=0.0)
    attempts = Column(Integer, nullable=False, default=0)
    correct = Column(Integer, nullable=False, default=0)
    evidence = Column(JSON, nullable=False, default=dict)
    last_updated = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    __table_args__ = (UniqueConstraint("user_id", "skill", name="uq_mastery_user_skill"),)


# ---------------------------------------------------------------------------
# AI mentor
# ---------------------------------------------------------------------------


class AIMentorConversation(Base):
    __tablename__ = "ai_mentor_conversations"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    kind = Column(String(30), nullable=False, default="mentor")
    title = Column(String(200), nullable=False, default="New conversation")
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True)
    context = Column(JSON, nullable=False, default=dict)
    message_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    messages = relationship("AIMentorMessage", back_populates="conversation", cascade="all, delete-orphan", order_by="AIMentorMessage.id")
    lesson = relationship("Lesson")


class AIMentorMessage(Base):
    __tablename__ = "ai_mentor_messages"

    id = Column(Integer, primary_key=True)
    conversation_id = Column(Integer, ForeignKey("ai_mentor_conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    meta = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime, nullable=False, default=utcnow)

    conversation = relationship("AIMentorConversation", back_populates="messages")
