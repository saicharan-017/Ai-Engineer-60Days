# AI Engineer 60

A guided, interactive path from Python beginner to entry-level AI engineer. The FastAPI backend owns curriculum content, learner progress, quizzes, coding practice, projects, gamification, AI mentoring and interviews; a React/Vite SPA consumes the same-origin `/api` surface.

## Product overview

- **45 study days across 8 weeks** (about 2 hours/day, Sundays off), with a document-intelligence capstone.
- **Backend:** FastAPI + SQLAlchemy 2, SQLite for local development, PostgreSQL in production.
- **Frontend:** React 19 + Vite 6 + Tailwind, proxying `/api` to the backend in development.
- **Code execution:** learner code is sent to Judge0 (public Judge0 CE by default); the local runner is development-only.
- **AI:** optional Gemini or OpenAI-compatible provider; a deterministic offline curriculum coach is always available as a fallback.
- **Auth:** Argon2 password hashes and HS256 JWTs delivered via an HTTP cookie.

## 45-day / 8-week schedule

Dates come from `backend/app/config.py` (`COURSE_START_DATE=2026-12-10`, `COURSE_END_DATE=2027-01-30`) and `backend/app/content/schema.py`. Days are mapped as `week = (day - 1) // 6 + 1`.

| Week | Days | Focus |
| --- | --- | --- |
| 1 | 1–6 | Python foundations |
| 2 | 7–12 | Control flow and collections |
| 3 | 13–18 | Functions, files and resilience |
| 4 | 19–24 | OOP, Git and SQL |
| 5 | 25–30 | SQL joins and DSA |
| 6 | 31–36 | Backend engineering |
| 7 | 37–42 | AI and LLM foundations |
| 8 | 43–45 | RAG, agents and capstone |

## Architecture

```text
Browser (React/Vite SPA)
        |
        | same-origin /api  (dev: Vite proxy -> 127.0.0.1:8000)
        |                   (docker: nginx proxy -> backend:8000)
        v
FastAPI app.main:app
        |
        +--> SQLAlchemy --> SQLite (dev) / PostgreSQL 16 (compose + production)
        +--> httpx -------> Judge0 CE or self-hosted Judge0 (isolated Python runs)
        +--> httpx -------> Gemini or OpenAI-compatible API (server-side keys only)
```

- `backend/app/main.py` mounts all routers under `/api`, adds CORS and security headers, and runs `init_db()` on startup.
- `backend/app/database.py` builds the engine/session factory and `Base` metadata.
- `backend/app/seed.py` loads curriculum, problems, projects, achievements, assessments and demo accounts.
- `frontend/src/lib/api.ts` calls `/api...` with `credentials: "include"`.

## Prerequisites

- Python 3.13 (the environment used for this project is 3.13.6).
- Node.js 22+ and npm (for the Docker frontend image; local Vite also works on recent LTS Node).
- Docker + Docker Compose **only if** using the container deployment.
- Network access to Judge0 for code execution, and to an AI provider if you want live AI responses.

## Local setup

```powershell
# From the repository root
cd "D:\AI Engineer"

# Environment files (no real secrets)
Copy-Item .env.example .env            # used by docker compose
Copy-Item .env.example backend\.env    # used when running the backend from backend/

# Backend
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Frontend (from a second terminal, back at the repository root)
cd frontend
npm install
```

macOS/Linux equivalents: `python3.13 -m venv backend/.venv`, `source backend/.venv/bin/activate`, `pip install -r backend/requirements.txt`.

`backend/.env` is read by `pydantic-settings` because `Settings` uses `env_file=".env"` relative to the process working directory. Docker Compose reads the root `.env`.

### Seed data

Run from `backend/` so `app` is importable:

```powershell
cd backend
.\.venv\Scripts\python.exe -m app.seed
```

Seeding is idempotent (it skips curriculum that already exists). With no `SEED_*` overrides the seeded logins are:

| Role | Email | Password |
| --- | --- | --- |
| Admin | `admin@aiengineer60.dev` | `AdminPass123!` |
| Demo student | `demo@aiengineer60.dev` | `DemoPass123!` |

The values are defaults in `backend/app/config.py`; override `SEED_ADMIN_*` / `SEED_DEMO_*` in your environment before seeding if you change them. Set `SEED_DEMO_DATA=false` to skip fabricated demo progress.

## Environment variables

`.env.example` lists every setting read by `backend/app/config.py`. Highlights:

| Variable(s) | Purpose |
| --- | --- |
| `APP_NAME`, `ENVIRONMENT`, `DEBUG` | App identity and mode (`development`, `test`, `production`). |
| `SECRET_KEY` | HS256 JWT signing key; rotate from the development default in production. |
| `ACCESS_TOKEN_MINUTES`, `COOKIE_NAME`, `COOKIE_SECURE`, `COOKIE_SAMESITE` | Cookie/JWT settings (cookie name defaults to `ae60_session`). |
| `DATABASE_URL` | SQLAlchemy URL; default `sqlite:///./ai_engineer_60.db`. |
| `CORS_ORIGINS`, `APP_BASE_URL` | Comma-separated allowed origins and public base URL. |
| `COURSE_START_DATE`, `COURSE_END_DATE`, `MASTERY_THRESHOLD`, `REQUIRE_EMAIL_VERIFICATION` | Course defaults. |
| `AI_PROVIDER`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`, `AI_TIMEOUT_SECONDS` | AI backend selection and credentials. |
| `EXECUTION_PROVIDER`, `JUDGE0_URL`, `JUDGE0_API_KEY`, `JUDGE0_PYTHON_ID`, `EXECUTION_TIMEOUT_SECONDS`, `ALLOW_LOCAL_EXECUTION`, `CODE_DAILY_QUOTA`, `AI_DAILY_QUOTA`, `MAX_OUTPUT_CHARS` | Code runner configuration and quotas. |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI`, `ADMIN_EMAILS` | Google sign-in and the emails that receive the admin role. |
| `SEED_ACCOUNTS`, `SEED_*`, `SMTP_*` | Demo/admin seed accounts and optional email verification delivery. Set `SEED_ACCOUNTS=false` in production. |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Consumed by `docker-compose.yml` for the PostgreSQL service. |

The frontend does **not** read any `VITE_*` variables: `frontend/src/lib/api.ts` hardcodes the relative `/api` prefix, and routing is handled by the Vite dev proxy or nginx. `VITE_API_URL` is therefore not needed.

## Development commands

```powershell
# Terminal 1 - API (http://127.0.0.1:8000)
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000

# Terminal 2 - SPA (http://127.0.0.1:5173)
cd frontend
npm run dev
```

## Verification commands

```powershell
# API health (expects status=ok, database=connected)
curl http://127.0.0.1:8000/api/health

# Verify all 45 worked examples still produce their documented output
cd backend
.\.venv\Scripts\python.exe scripts\verify_content.py

# Optional: pytest is installed, but this repository currently has no test suite
.\.venv\Scripts\python.exe -m pytest

# Frontend type-check + production bundle
cd frontend
npm run build

# Database schema (Alembic against whatever DATABASE_URL is set)
cd backend
.\.venv\Scripts\python.exe -m alembic upgrade head
```

## API notes

- Interactive docs: `http://127.0.0.1:8000/api/docs`; ReDoc: `/api/redoc`; OpenAPI JSON: `/api/openapi.json`.
- Health: `/api/health` reports environment, database state, AI provider and execution provider.
- All feature routers are prefixed with `/api`; the frontend uses relative URLs with cookies.
- Auth endpoints live under `/api/auth`; those responses are marked `Cache-Control: no-store`.
- Common security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`) are applied globally.

## Code execution

- `EXECUTION_PROVIDER=judge0` is the default. `JUDGE0_URL` defaults to `https://ce.judge0.com` and Python language id `71`.
- If `JUDGE0_API_KEY` is set, the backend sends it as both `X-Auth-Token` and `X-RapidAPI-Key` for self-hosted/RapidAPI setups.
- Requests set CPU/wall limits, 128 MB memory, `enable_network: false`, and cap returned output at `MAX_OUTPUT_CHARS`.
- Function-style problems inject a server-side harness that embeds inputs only; expected outputs stay on the server.
- `EXECUTION_PROVIDER=local` uses a restricted development subprocess. It is disabled by default (`ALLOW_LOCAL_EXECUTION=false`) and the code refuses to run it when `ENVIRONMENT=production`.
- Per-user daily quotas are configured with `CODE_DAILY_QUOTA` and `AI_DAILY_QUOTA`.

## AI provider notes

- `AI_PROVIDER=auto` prefers Gemini when `GEMINI_API_KEY` exists, then an OpenAI-compatible endpoint when `OPENAI_API_KEY` exists.
- A free Google AI Studio Gemini key is enough for local development; no paid plan or subscription is required. Free-tier rate limits apply, so transient failures are retried before falling back.
- The backend also inherits provider keys already exported in the shell. For local development you can set `GEMINI_API_KEY` in the terminal before starting Uvicorn instead of creating `backend/.env`; do not paste the key into frontend files or commit it.
- Use `AI_PROVIDER=gemini`, `openai`/`openai-compatible`, or `local` to force a path.
- OpenAI-compatible services only need `OPENAI_BASE_URL`, `OPENAI_MODEL` and a key; keys never reach the browser.
- Maya now sends explanations, answer feedback, hints, and debugging help through the configured provider. Grading, question order, and curriculum facts stay deterministic in the application, so the model cannot change your score or skip a check.
- With no key — or if the provider errors/timeouts repeatedly — responses come from the built-in deterministic `curriculum-coach`, so learning flows continue offline.

## PostgreSQL and production notes

- Installed driver: `psycopg[binary]==3.2.3`; use `DATABASE_URL=postgresql+psycopg://user:password@host:5432/db`.
- `pool_pre_ping=True` is enabled; SQLite-only journal/foreign-key pragmas are skipped for PostgreSQL.
- Run `alembic upgrade head`, then `python -m app.seed`, before serving traffic. API startup also calls `init_db()` to create any missing tables.
- Set a strong random `SECRET_KEY`, `ENVIRONMENT=production`, explicit `CORS_ORIGINS`, and `COOKIE_SECURE=true` only when serving over HTTPS.
- Do not expose PostgreSQL publicly; keep provider keys, Judge0 tokens and the signing key in server-side environment variables only.

Alembic lives in `backend/` (`alembic.ini`, `alembic/`), reads the same settings as the app and includes an initial metadata migration. After changing `backend/app/models.py`:

```powershell
cd backend
.\.venv\Scripts\python.exe -m alembic revision --autogenerate -m "describe change"
.\.venv\Scripts\python.exe -m alembic upgrade head
```

## Public deployment (free tiers)

See [DEPLOY.md](DEPLOY.md) for the recommended Render + Neon deployment with Google sign-in. The root `Dockerfile` builds the SPA and API into one image, and `render.yaml` provisions it as a free Web Service. Google sign-in uses the free Google Cloud OAuth flow; credentials stay in server-side environment variables.

## Deployment with Docker Compose (self-hosted / VPS)

```powershell
# From the repository root; edit .env first
docker compose build
docker compose up -d
docker compose ps

# One-time setup inside the backend container
docker compose exec backend python -m alembic upgrade head
docker compose exec backend python -m app.seed

docker compose logs -f backend
```

- `frontend` is published on `http://localhost:3000` and proxies `/api` to `backend:8000` via `frontend/nginx.conf`, including SPA fallback to `/index.html`.
- `backend` is published on `http://localhost:8000`; `postgres:16` is internal and uses the named volume `postgres_data`.
- Compose overrides `DATABASE_URL` with the PostgreSQL service URL and sets `ENVIRONMENT=production`, `DEBUG=false` and a `localhost:3000` CORS origin. Adjust those for your real domain.
- Self-hosted Judge0 is optional and **not included** in `docker-compose.yml`: Docker is unavailable in this local environment, so the stack defaults to the public Judge0 CE endpoint. For production, run Judge0 separately and set `JUDGE0_URL`/`JUDGE0_API_KEY`/`JUDGE0_PYTHON_ID` to match that deployment.

## Security and isolation

- Learner-owned tables use `user_id` foreign keys with indexes to support per-user data isolation.
- Passwords are Argon2-hashed; Google sign-in verifies the ID token audience and email verification before creating a session. JWTs are HS256 and stored in a cookie that is `HttpOnly` and `SameSite=lax` by default.
- Learner Python runs remotely in Judge0 with no network access and hard resource limits; the local development runner cannot start in production.
- All AI/provider credentials and Judge0 tokens stay on the backend; the SPA never receives them.
- Change the seeded demo/admin passwords and the default `SECRET_KEY` before exposing the service.
