# Public deployment guide (free tiers)

This deploys the whole app as **one Docker service**: the React SPA and the FastAPI share one origin, so the session cookie and Google OAuth callback just work.

Recommended free stack:

- **Render** free Web Service — runs the Docker image.
- **Neon** free PostgreSQL — managed database, no server to maintain.
- **Google Cloud OAuth** — free Web OAuth client for “Continue with Google”.
- **Gemini free tier** — live AI replies. If rate-limited, Maya falls back to the built-in curriculum coach.

Free tiers can sleep or have usage limits; verify current limits when you sign up. No paid subscription is required for the app itself.

---

## 1. Put the code on GitHub

Render deploys from a Git repository. The workspace is not a Git repo yet, so from `D:\AI Engineer`:

```powershell
git init
git add .
git commit -m "AI Engineer 60 public deployment"
git remote add origin https://github.com/<your-username>/ai-engineer-60.git
git push -u origin main
```

Never commit `.env`, database files, or OAuth secrets. `.gitignore` already excludes them.

---

## 2. Create the free database

1. Sign up at <https://neon.tech> and create a project.
2. Copy the connection string. It looks like:
   `postgresql://user:password@ep-xxx.region.aws.neon.tech/neondb`
3. The app accepts this directly; it automatically converts it to the `psycopg` driver URL.
4. Keep the connection string private — it goes only into Render environment variables.

---

## 3. Create Google OAuth credentials

1. Go to <https://console.cloud.google.com/> and create a project.
2. Open **APIs & Services → OAuth consent screen**.
   - Choose **External**.
   - Fill in the app name, user support email, and developer email.
   - Add the Render domain (for example `onrender.com`) under **Authorized domains**.
   - Add your own Google email as a **Test user** while testing.
   - To allow anyone to sign in, publish the app. Google may ask for verification if you use a custom branding/domain; the requested scopes (`openid`, `email`, `profile`) are basic.
3. Open **Credentials → Create Credentials → OAuth client ID**.
   - Application type: **Web application**.
   - Authorized redirect URI: `https://<your-render-app>.onrender.com/api/auth/google/callback`
   - Use the exact Render URL you will deploy. If you add a custom domain later, add that callback URL too.
4. Copy the **Client ID** and **Client secret**.

Do not paste the secret into chat, code, or the browser. It belongs only in Render environment variables.

---

## 4. Deploy on Render

1. Sign up at <https://render.com>.
2. Click **New → Blueprint** and connect the GitHub repository.
3. Render reads `render.yaml` and creates the free Web Service.
4. Fill the environment variables marked `sync: false`:

| Variable | Value |
| --- | --- |
| `DATABASE_URL` | Neon connection string from step 2 |
| `APP_BASE_URL` | `https://<your-render-app>.onrender.com` |
| `CORS_ORIGINS` | Same URL as `APP_BASE_URL` |
| `GOOGLE_CLIENT_ID` | Client ID from step 3 |
| `GOOGLE_CLIENT_SECRET` | Client secret from step 3 |
| `ADMIN_EMAILS` | Your Google email, comma-separated if more than one |
| `GEMINI_API_KEY` | Optional free Google AI Studio key for live AI replies |

`SECRET_KEY` is generated automatically by the blueprint. `SEED_ACCOUNTS=false` is already set, so public visitors will not see demo/admin passwords.

5. Deploy. The entrypoint runs `alembic upgrade head` and seeds the curriculum automatically.
6. Open `https://<your-render-app>.onrender.com/api/health` — it should return `"status": "ok"`.

---

## 5. Sign in

- Click **Continue with Google** on the login page.
- The first user whose email is listed in `ADMIN_EMAILS` gets the admin role automatically.
- Email/password registration still works.
- The seeded demo/admin shortcuts are hidden in production builds.

---

## Notes and limits

- Render free services sleep after inactivity; the first request after sleep can be slow.
- Neon free projects have storage/compute limits suitable for a small cohort.
- Public Judge0 CE is used for code execution. For heavy traffic, run your own Judge0 and set `JUDGE0_URL` / `JUDGE0_API_KEY`.
- Gemini free tier has rate limits. The backend retries briefly and falls back to the deterministic curriculum coach.
- Student data is isolated per user; admin APIs require the admin role.
- For a custom domain, update `APP_BASE_URL`, `CORS_ORIGINS`, and the Google authorized redirect URI, then redeploy.

---

## Optional: local Docker test before pushing

```powershell
docker build -t ai-engineer-60 .
docker run --rm -p 8000:8000 `
  -e ENVIRONMENT=production `
  -e DATABASE_URL="sqlite:///./test.db" `
  -e APP_BASE_URL="http://localhost:8000" `
  -e CORS_ORIGINS="http://localhost:8000" `
  -e SECRET_KEY="local-test-secret-change-me" `
  -e SEED_ACCOUNTS=false `
  ai-engineer-60
```

Then open <http://localhost:8000>. Docker is not available in the current local environment, so this is a verification step for a machine that has Docker.
