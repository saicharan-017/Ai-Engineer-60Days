from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import require_admin
from ..models import (
    AIMentorConversation,
    Assessment,
    CodingProblem,
    CodingSubmission,
    Course,
    LearningActivity,
    LearningProgress,
    Lesson,
    LessonQuestion,
    LessonSection,
    Module,
    Project,
    ProjectProgress,
    QuestionAttempt,
    QuizAttempt,
    User,
    UserProfile,
    utcnow,
)
from ..schemas import (
    AdminUserUpdate,
    AssessmentUpdate,
    LessonUpdate,
    ProblemCreate,
    ProblemUpdate,
    ProjectAdminUpdate,
    QuestionCreate,
    QuestionUpdate,
    SectionUpdate,
)
from ..services.grading import public_question
from ..services.progress import canonical_skill
from .helpers import get_lesson, iso, profile_payload, serialize_problem

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/overview")
def overview(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    now = utcnow()
    week_ago = now - timedelta(days=7)
    user_count = db.execute(select(func.count(User.id))).scalar_one()
    active_users = db.execute(select(func.count(User.id)).where(User.is_active.is_(True))).scalar_one()
    admins = db.execute(select(func.count(User.id)).where(User.role == "admin")).scalar_one()
    lessons = db.execute(select(func.count(Lesson.id))).scalar_one()
    published = db.execute(select(func.count(Lesson.id)).where(Lesson.is_published.is_(True))).scalar_one()
    sections = db.execute(select(func.count(LessonSection.id))).scalar_one()
    questions = db.execute(select(func.count(LessonQuestion.id))).scalar_one()
    problems = db.execute(select(func.count(CodingProblem.id))).scalar_one()
    projects = db.execute(select(func.count(Project.id))).scalar_one()
    assessments = db.execute(select(func.count(Assessment.id))).scalar_one()
    completions = db.execute(
        select(func.count(LearningProgress.id)).where(LearningProgress.status == "completed")
    ).scalar_one()
    submissions = db.execute(select(func.count(CodingSubmission.id))).scalar_one()
    accepted = db.execute(
        select(func.count(CodingSubmission.id)).where(CodingSubmission.status == "accepted")
    ).scalar_one()
    quiz_passes = db.execute(
        select(func.count(QuizAttempt.id)).where(QuizAttempt.passed.is_(True), QuizAttempt.completed_at.is_not(None))
    ).scalar_one()
    conversations = db.execute(select(func.count(AIMentorConversation.id))).scalar_one()
    active_week = db.execute(
        select(func.count(func.distinct(LearningActivity.user_id))).where(
            LearningActivity.occurred_at >= week_ago
        )
    ).scalar_one()
    recent_users = db.execute(select(User).order_by(User.created_at.desc()).limit(8)).scalars().all()
    content_health = []
    for lesson in db.execute(select(Lesson).order_by(Lesson.day_number)).scalars().all():
        if len(lesson.questions) != 5 or len(lesson.sections) < 9:
            content_health.append(
                {
                    "day": lesson.day_number,
                    "title": lesson.title,
                    "questions": len(lesson.questions),
                    "sections": len(lesson.sections),
                }
            )
    activity = db.execute(
        select(
            LearningActivity.activity_date,
            func.count(LearningActivity.id),
            func.sum(LearningActivity.minutes),
            func.sum(LearningActivity.xp),
        )
        .where(LearningActivity.activity_date >= (now.date() - timedelta(days=13)))
        .group_by(LearningActivity.activity_date)
        .order_by(LearningActivity.activity_date)
    ).all()
    return {
        "users": {"total": user_count, "active": active_users, "admins": admins, "active_this_week": active_week},
        "content": {
            "lessons": lessons,
            "published_lessons": published,
            "sections": sections,
            "questions": questions,
            "problems": problems,
            "projects": projects,
            "assessments": assessments,
            "content_health_issues": content_health,
        },
        "learning": {
            "lesson_completions": completions,
            "submissions": submissions,
            "accepted_submissions": accepted,
            "quiz_passes": quiz_passes,
            "mentor_conversations": conversations,
        },
        "activity": [
            {
                "date": iso(row[0]),
                "events": int(row[1] or 0),
                "minutes": int(row[2] or 0),
                "xp": int(row[3] or 0),
            }
            for row in activity
        ],
        "recent_users": [
            {
                "id": user.id,
                "email": user.email,
                "display_name": user.profile.display_name if user.profile else "",
                "role": user.role,
                "is_active": user.is_active,
                "created_at": iso(user.created_at),
                "last_login_at": iso(user.last_login_at),
            }
            for user in recent_users
        ],
    }


@router.get("/users")
def list_users(
    search: str | None = None,
    role: str | None = Query(default=None, pattern="^(student|admin)$"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    stmt = select(User)
    if search:
        pattern = f"%{search.strip()}%"
        stmt = stmt.join(UserProfile, UserProfile.user_id == User.id, isouter=True).where(
            (User.email.ilike(pattern)) | (UserProfile.display_name.ilike(pattern))
        )
    if role:
        stmt = stmt.where(User.role == role)
    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
    users = db.execute(stmt.order_by(User.created_at.desc()).limit(limit).offset(offset)).scalars().all()
    items = []
    for user in users:
        profile = user.profile
        completions = db.execute(
            select(func.count(LearningProgress.id)).where(
                LearningProgress.user_id == user.id, LearningProgress.status == "completed"
            )
        ).scalar_one()
        solved = db.execute(
            select(func.count(func.distinct(CodingSubmission.problem_id))).where(
                CodingSubmission.user_id == user.id, CodingSubmission.status == "accepted"
            )
        ).scalar_one()
        items.append(
            {
                "id": user.id,
                "email": user.email,
                "display_name": profile.display_name if profile else "",
                "role": user.role,
                "is_active": user.is_active,
                "email_verified": user.email_verified,
                "xp": profile.xp if profile else 0,
                "streak": profile.streak if profile else 0,
                "lessons_completed": completions,
                "problems_solved": solved,
                "created_at": iso(user.created_at),
                "last_login_at": iso(user.last_login_at),
            }
        )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/users/{user_id}")
def user_detail(user_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    profile = user.profile
    return {
        "user": profile_payload(user, profile) if profile else {"id": user.id, "email": user.email, "role": user.role},
        "activity": db.execute(
            select(func.count(LearningActivity.id)).where(LearningActivity.user_id == user.id)
        ).scalar_one(),
        "attempts": db.execute(
            select(func.count(QuizAttempt.id)).where(QuizAttempt.user_id == user.id)
        ).scalar_one(),
        "questions": db.execute(
            select(func.count(QuestionAttempt.id)).where(QuestionAttempt.user_id == user.id)
        ).scalar_one(),
    }


@router.patch("/users/{user_id}")
def update_user(
    user_id: int,
    payload: AdminUserUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    data = payload.model_dump(exclude_unset=True)
    if user.id == admin.id and data.get("is_active") is False:
        raise HTTPException(status_code=400, detail="You cannot disable your own administrator account")
    if user.id == admin.id and data.get("role") == "student":
        raise HTTPException(status_code=400, detail="You cannot remove your own administrator role")
    if "is_active" in data and data["is_active"] is not None:
        user.is_active = data["is_active"]
    if "role" in data and data["role"]:
        if user.role == "admin" and data["role"] != "admin":
            remaining = db.execute(
                select(func.count(User.id)).where(User.role == "admin", User.id != user.id)
            ).scalar_one()
            if remaining == 0:
                raise HTTPException(status_code=400, detail="At least one administrator must remain")
        user.role = data["role"]
    if data.get("display_name"):
        profile = user.profile
        if not profile:
            profile = UserProfile(user_id=user.id, display_name=data["display_name"])
            db.add(profile)
        else:
            profile.display_name = data["display_name"]
    db.commit()
    return {"ok": True, "message": "User updated"}


@router.patch("/users/{user_id}/access")
def update_access(
    user_id: int,
    payload: AdminUserUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return update_user(user_id, payload, admin, db)


@router.get("/lessons")
def lessons(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.execute(
        select(Lesson).join(Module).order_by(Module.week_number, Lesson.day_number)
    ).scalars().all()
    return {
        "items": [
            {
                "id": lesson.id,
                "day": lesson.day_number,
                "week": lesson.module.week_number if lesson.module else None,
                "title": lesson.title,
                "summary": lesson.summary,
                "goal": lesson.goal,
                "objectives": lesson.objectives or [],
                "skills": lesson.skills or [],
                "is_published": lesson.is_published,
                "study_date": iso(lesson.study_date),
                "section_count": len(lesson.sections),
                "question_count": len(lesson.questions),
            }
            for lesson in rows
        ]
    }


@router.patch("/lessons/{day}")
def update_lesson(
    day: int,
    payload: LessonUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    lesson = get_lesson(db, day)
    for field, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(lesson, field, value)
    lesson.content_version = (lesson.content_version or 1) + 1
    db.commit()
    return {"ok": True, "message": f"Day {day} updated", "lesson": {"day": day, "title": lesson.title}}


@router.patch("/lessons/{day}/sections/{section_id}")
def update_section(
    day: int,
    section_id: int,
    payload: SectionUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    lesson = get_lesson(db, day)
    section = db.get(LessonSection, section_id)
    if not section or section.lesson_id != lesson.id:
        raise HTTPException(status_code=404, detail="Section not found for this lesson")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(section, field, value)
    lesson.content_version = (lesson.content_version or 1) + 1
    db.commit()
    return {"ok": True, "message": "Section updated"}


@router.get("/lessons/{day}/questions")
def lesson_questions(day: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    lesson = get_lesson(db, day)
    return {
        "items": [
            {
                **public_question(question),
                "answer": question.answer,
                "explanation": question.explanation,
                "misconception": question.misconception,
                "anchor_order": question.anchor_order,
                "order_index": question.order_index,
            }
            for question in lesson.questions
        ]
    }


@router.post("/lessons/{day}/questions", status_code=201)
def create_question(
    day: int,
    payload: QuestionCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if payload.lesson_day != day:
        raise HTTPException(status_code=400, detail="lesson_day must match the route")
    lesson = get_lesson(db, day)
    if payload.kind == "mcq" and payload.options:
        index = payload.answer.get("index")
        if not isinstance(index, int) or not 0 <= index < len(payload.options):
            raise HTTPException(status_code=422, detail="MCQ answer.index must point to a valid option")
    question = LessonQuestion(
        lesson_id=lesson.id,
        kind=payload.kind,
        prompt=payload.prompt,
        options=payload.options,
        answer=payload.answer,
        explanation=payload.explanation,
        misconception=payload.misconception,
        concept=payload.concept,
        skill=canonical_skill(payload.skill),
        difficulty=payload.difficulty,
        anchor_order=payload.anchor_order,
        order_index=len(lesson.questions),
    )
    db.add(question)
    lesson.content_version = (lesson.content_version or 1) + 1
    db.commit()
    db.refresh(question)
    return {"ok": True, "id": question.id, "message": "Question created"}


@router.patch("/questions/{question_id}")
def update_question(
    question_id: int,
    payload: QuestionUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    question = db.get(LessonQuestion, question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    data = payload.model_dump(exclude_unset=True)
    if "options" in data and data["options"] is not None:
        question.options = data["options"]
        index = (question.answer or {}).get("index")
        if index is not None and not 0 <= int(index) < len(data["options"]):
            raise HTTPException(status_code=422, detail="The existing answer index is invalid for the new options")
    for field in ("prompt", "answer", "explanation", "misconception", "concept", "skill", "difficulty"):
        if field in data and data[field] is not None:
            setattr(question, field, canonical_skill(data[field]) if field == "skill" else data[field])
    db.commit()
    return {"ok": True, "message": "Question updated"}


@router.delete("/questions/{question_id}")
def delete_question(question_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    question = db.get(LessonQuestion, question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    lesson_id = question.lesson_id
    remaining = db.execute(
        select(func.count(LessonQuestion.id)).where(
            LessonQuestion.lesson_id == lesson_id, LessonQuestion.id != question.id
        )
    ).scalar_one()
    if remaining < 1:
        raise HTTPException(status_code=400, detail="A lesson must retain at least one understanding check")
    db.delete(question)
    db.commit()
    return {"ok": True, "message": "Question deleted"}


@router.get("/problems")
def admin_problems(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.execute(select(CodingProblem).order_by(CodingProblem.order_index)).scalars().all()
    return {
        "items": [serialize_problem(problem, include_solution=True) for problem in rows],
        "total": len(rows),
    }


@router.post("/problems", status_code=201)
def create_problem(
    payload: ProblemCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    existing = db.execute(select(CodingProblem).where(CodingProblem.slug == payload.slug)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="A problem with this slug already exists")
    order = db.execute(select(func.max(CodingProblem.order_index))).scalar_one() or 0
    problem = CodingProblem(
        order_index=order + 1,
        **payload.model_dump(),
    )
    db.add(problem)
    db.commit()
    db.refresh(problem)
    return {"ok": True, "id": problem.id, "slug": problem.slug, "message": "Problem created"}


@router.patch("/problems/{problem_id}")
def update_problem(
    problem_id: int,
    payload: ProblemUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    problem = db.get(CodingProblem, problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(problem, field, value)
    db.commit()
    return {"ok": True, "message": "Problem updated"}


@router.delete("/problems/{problem_id}")
def delete_problem(problem_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    problem = db.get(CodingProblem, problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    db.delete(problem)
    db.commit()
    return {"ok": True, "message": "Problem deleted"}


@router.get("/assessments")
def admin_assessments(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.execute(select(Assessment).order_by(Assessment.week_number)).scalars().all()
    return {
        "items": [
            {
                "id": assessment.id,
                "slug": assessment.slug,
                "week_number": assessment.week_number,
                "title": assessment.title,
                "description": assessment.description,
                "duration_minutes": assessment.duration_minutes,
                "pass_threshold": assessment.pass_threshold,
                "question_count": len(assessment.questions),
                "coding_problem": assessment.coding_problem.title if assessment.coding_problem else None,
                "is_published": assessment.is_published,
            }
            for assessment in rows
        ]
    }


@router.patch("/assessments/{assessment_id}")
def update_assessment(
    assessment_id: int,
    payload: AssessmentUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    assessment = db.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(assessment, field, value)
    db.commit()
    return {"ok": True, "message": "Assessment updated"}


@router.get("/projects")
def admin_projects(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.execute(select(Project).order_by(Project.order_index)).scalars().all()
    return {
        "items": [
            {
                "id": project.id,
                "slug": project.slug,
                "title": project.title,
                "subtitle": project.subtitle,
                "level": project.level,
                "week_number": project.week_number,
                "milestone_count": len(project.milestones or []),
                "xp_reward": project.xp_reward,
                "is_capstone": project.is_capstone,
            }
            for project in rows
        ]
    }


@router.patch("/projects/{project_id}")
def update_project(
    project_id: int,
    payload: ProjectAdminUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(project, field, value)
    db.commit()
    return {"ok": True, "message": "Project updated"}


@router.get("/diagnostics")
def diagnostics(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    course = db.execute(select(Course).where(Course.slug == "ai-engineer-60")).scalar_one_or_none()
    orphan_questions = db.execute(
        select(func.count(LessonQuestion.id)).where(~LessonQuestion.lesson_id.in_(select(Lesson.id)))
    ).scalar_one()
    return {
        "course": {
            "seeded": course is not None,
            "start": iso(course.start_date) if course else None,
            "end": iso(course.end_date) if course else None,
            "total_days": course.total_days if course else 0,
        },
        "database": {"users": db.execute(select(func.count(User.id))).scalar_one(), "orphan_questions": orphan_questions},
        "runtime": {
            "environment": settings.environment,
            "generated_at": iso(utcnow()),
            "ai_configured": bool(settings.gemini_api_key or settings.openai_api_key),
            "execution_provider": settings.execution_provider,
        },
    }
