from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from .api import (
    achievements,
    admin,
    analytics,
    assessments,
    auth,
    code,
    coding,
    dashboard,
    interviews,
    learning,
    mentor,
    projects,
)
from .config import settings
from .database import SessionLocal, init_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logger = logging.getLogger("ai_engineer_60")
FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend_dist"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("AI Engineer 60 API starting in %s mode", settings.environment)
    if settings.is_production and settings.secret_key.startswith("change-me"):
        logger.error("SECRET_KEY is still the development default. Rotate it before serving production traffic.")
    yield
    logger.info("AI Engineer 60 API stopped")


app = FastAPI(
    title="AI Engineer 60 API",
    description=(
        "The backend for AI Engineer 60: a 45-day guided path from Python beginner to entry-level AI engineer. "
        "All AI provider keys and code execution credentials remain on the server."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api"
for router in (
    auth.router,
    dashboard.router,
    learning.router,
    code.router,
    coding.router,
    assessments.router,
    projects.router,
    mentor.router,
    interviews.router,
    analytics.router,
    achievements.router,
    admin.router,
):
    app.include_router(router, prefix=API_PREFIX)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    started = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["X-Process-Time-Ms"] = str(round((time.perf_counter() - started) * 1000, 1))
    if request.url.path.startswith(f"{API_PREFIX}/auth"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    message = exc.detail if isinstance(exc.detail, str) else "Request failed"
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "error": {"message": message, "status": exc.status_code}},
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for item in exc.errors():
        location = ".".join(str(part) for part in item.get("loc", []) if part not in {"body", "query", "path"})
        errors.append({"field": location, "message": item.get("msg", "Invalid value")})
    message = errors[0]["message"] if errors else "Please check the submitted values"
    return JSONResponse(
        status_code=422,
        content={
            "detail": message,
            "errors": errors,
            "error": {"message": message, "status": 422},
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Something went wrong on our side. Your progress is safe — please try again.",
            "error": {"message": "Internal server error", "status": 500},
        },
    )


@app.get(f"{API_PREFIX}/health", tags=["system"])
def health():
    database_ok = True
    detail = "ok"
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
    except Exception as exc:  # pragma: no cover - environment dependent
        database_ok = False
        detail = str(exc)
    return {
        "status": "ok" if database_ok else "degraded",
        "database": "connected" if database_ok else "unavailable",
        "detail": detail,
        "environment": settings.environment,
        "ai_provider": settings.ai_provider,
        "execution_provider": settings.execution_provider,
        "version": "1.0.0",
    }


@app.get("/", tags=["system"])
def root():
    index = FRONTEND_DIR / "index.html"
    if index.is_file():
        return FileResponse(index)
    return {
        "name": "AI Engineer 60 API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "health": "/api/health",
    }


if (FRONTEND_DIR / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")


@app.get("/{full_path:path}", include_in_schema=False)
def spa_fallback(full_path: str):
    """Serve the built SPA for browser routes when the frontend is bundled."""
    if not (FRONTEND_DIR / "index.html").is_file():
        raise HTTPException(status_code=404, detail="Not found")
    if full_path.startswith("api/") or full_path.startswith("api"):
        raise HTTPException(status_code=404, detail="Not found")
    candidate = (FRONTEND_DIR / full_path).resolve()
    if candidate.is_file() and str(candidate).startswith(str(FRONTEND_DIR.resolve())):
        return FileResponse(candidate)
    return FileResponse(FRONTEND_DIR / "index.html")
