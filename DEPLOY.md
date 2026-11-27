# Full public deployment guide (free tiers)

This deploys the entire app as **one Docker service**: the React SPA and the FastAPI share one domain, so the session cookie and Google OAuth callback work without CORS or cross-site cookie problems.

Recommended free stack:

- **Render** free Web Service — runs the Docker image.
- **Neon** free PostgreSQL — managed database, no server to maintain.
- **Google Cloud OAuth** — free Web OAuth client for “Continue with Google”.
- **Gemini free tier** — live AI replies. If Gemini is rate-limited, Maya falls back to the built-in curriculum coach.

Free tiers can sleep, have usage limits, or change their terms. Check the provider’s current limits when you sign up. The app itself needs no paid subscription.

> **Important:** Never paste database URLs, OAuth client secrets, or API keys into chat, screenshots, issues, or source code. They belong only in Render environment variables and Google Cloud Console.

---

## What is already done

- Code is committed and pushed to `https://github.com/saicharan-017/Ai-Engineer-60Days.git` on `main`.
- `render.yaml` defines a free Docker Web Service.
- The root `Dockerfile` builds the SPA and API into one image.
- `docker-entrypoint.sh` runs migrations and seeds curriculum content on startup.
- `.gitignore` excludes `.env`, database files, build artifacts, and secrets.
- Production hides the local demo/admin shortcuts and skips seeded demo/admin accounts.

Anyone can open the public URL. They can register with email/password or Google, then continue their own preparation. Per-user progress stays private.

---

## 1. Create the free PostgreSQL database on Neon

1. Go to <https://neon.tech> and sign up.
2. Create a new project (any region is fine).
3. Neon creates a database named `neondb` by default.
4. Copy the connection string. It looks like:

   ```text
   postgresql://USER:PASSWORD@ep-xxx.region.aws.neon.tech/neondb?sslmode=require
   ```

5. Keep this private. You will paste it once into Render as `DATABASE_URL`.
6. The app accepts this URL directly. It automatically converts `postgresql://` to the `psycopg` driver URL.

---

## 2. First Render deploy (do this before creating Google credentials)

You need the public Render URL before you can tell Google where to redirect users. So first deploy with Google variables blank.

1. Go to <https://render.com> and sign up.
2. Connect your GitHub account when prompted.
3. Click **New → Blueprint**.
4. Select this repository: `saicharan-017/Ai-Engineer-60Days`, branch `main`.
5. Render reads `render.yaml` and shows the environment variables.

   Fill them like this:

   | Variable | Value for first deploy |
   | --- | --- |
   | `DATABASE_URL` | The Neon connection string from step 1 |
   | `APP_BASE_URL` | `https://ai-engineer-60.onrender.com` if that name is available; otherwise leave blank for now |
   | `CORS_ORIGINS` | Same as `APP_BASE_URL`; leave blank if unsure |
   | `GOOGLE_CLIENT_ID` | Leave blank for the first deploy |
   | `GOOGLE_CLIENT_SECRET` | Leave blank for the first deploy |
   | `ADMIN_EMAILS` | Leave blank for the first deploy |
   | `GEMINI_API_KEY` | Optional; leave blank if you do not have a free Google AI Studio key |

   These are already set by `render.yaml`; do not change them unless you know why:

   | Variable | Value |
   | --- | --- |
   | `ENVIRONMENT` | `production` |
   | `DEBUG` | `false` |
   | `SECRET_KEY` | Generated automatically by Render |
   | `COOKIE_SECURE` | `true` |
   | `COOKIE_SAMESITE` | `lax` |
   | `SEED_ACCOUNTS` | `false` |
   | `SEED_DEMO_DATA` | `false` |
   | `AI_PROVIDER` | `auto` |
   | `EXECUTION_PROVIDER` | `judge0` |
   | `JUDGE0_URL` | `https://ce.judge0.com` |
   | `JUDGE0_PYTHON_ID` | `71` |

6. Click **Create Web Service**. Render will:
   - build the React app,
   - install Python dependencies,
   - run `alembic upgrade head`,
   - seed the 45-day curriculum,
   - start the API and SPA on one port.

7. Wait for the deploy to finish. Watch the logs. You should see messages like `Running database migrations...`, `Seeding curriculum...`, and `Application startup complete.`

8. Open the service dashboard and copy the exact public URL. It will look like:

   ```text
   https://ai-engineer-60.onrender.com
   ```

   or possibly with a suffix if that name was taken.

9. If this URL differs from what you entered in `APP_BASE_URL`, go to **Environment**, update `APP_BASE_URL` and `CORS_ORIGINS` to the exact URL, save, and redeploy.

At this point the app is live, but the Google button will be hidden because Google credentials are blank.

---

## 3. Create Google OAuth credentials

1. Go to <https://console.cloud.google.com/>.
2. Create or select a project, for example `ai-engineer-60`.
3. Open **APIs & Services → OAuth consent screen**.
4. Choose **External** and click **Create**.
5. Fill in:
   - **App name:** `AI Engineer 60`
   - **User support email:** your email
   - **Developer email:** your email
   - **Authorized domains:** add `onrender.com`
6. On the scopes page, keep the basic scopes: `openid`, `email`, `profile`. Do not add sensitive scopes.
7. On **Test users**, add your own Google email while testing.
8. Save and continue.
9. Open **Credentials → Create Credentials → OAuth client ID**.
10. Choose **Web application**.
11. Name it something like `AI Engineer 60 Web`.
12. Under **Authorized redirect URIs**, add exactly:

    ```text
    https://<your-render-url>/api/auth/google/callback
    ```

    Example:

    ```text
    https://ai-engineer-60.onrender.com/api/auth/google/callback
    ```

    Use the exact Render URL from step 2. No trailing slash. `https`, not `http`.

13. Click **Create**.
14. Copy the **Client ID** and **Client secret**.

### Publishing for “anyone”

While the OAuth app is in **Testing**, only users you added as Test users can sign in. To let anyone sign in:

- Publish the OAuth app from the consent screen page.
- If Google asks for verification, complete it. The requested scopes are basic, but Google still controls its own review process.
- Until verification is complete, some users may see an “unverified app” warning and Google may limit sign-in to test users.

---

## 4. Put Google credentials into Render

1. In Render, open the `ai-engineer-60` service.
2. Go to **Environment**.
3. Set:

   | Variable | Value |
   | --- | --- |
   | `GOOGLE_CLIENT_ID` | Client ID from Google |
   | `GOOGLE_CLIENT_SECRET` | Client secret from Google |
   | `ADMIN_EMAILS` | Your Google email. Add more emails separated by commas if needed. |
   | `GEMINI_API_KEY` | Optional free Google AI Studio key |

4. Save changes. Render usually redeploys automatically. If not, click **Manual Deploy → Deploy latest commit**.
5. Wait for the new deploy to finish.

`ADMIN_EMAILS` gives those Google accounts the admin role when they sign in. No database edit is needed.

---

## 5. Verify the public deployment

Open these URLs in your browser:

| URL | Expected result |
| --- | --- |
| `https://<your-render-url>/api/health` | JSON with `"status": "ok"` and `"database": "connected"` |
| `https://<your-render-url>/api/auth/providers` | `{"password":true,"google":true}` after Google credentials are set |
| `https://<your-render-url>/login` | Login page with **Continue with Google** |
| `https://<your-render-url>/dashboard` | Redirects to login when signed out; opens dashboard when signed in |

Then check the UI:

1. The login page shows **Continue with Google**.
2. There are no “Seeded demo learner” or “Administrator demo” buttons.
3. Click **Continue with Google**, choose your Google account, and approve.
4. You should land on `/dashboard?auth=google` with your name in the profile.
5. If your email is in `ADMIN_EMAILS`, the admin console is available.
6. Register a separate email/password account and confirm it starts with empty progress.
7. Open the mentor chat and ask a question. Diagnostics should show either `gemini` or the built-in `curriculum-coach` fallback.
8. Confirm AI never displays an API key.

---

## 6. Troubleshooting

| Problem | Likely cause | Fix |
| --- | --- | --- |
| Health shows `degraded` | Wrong `DATABASE_URL`, Neon paused, or SSL/network issue | Recheck the Neon connection string. It must include the password. Redeploy after changing it. |
| Google button not visible | `GOOGLE_CLIENT_ID` or `GOOGLE_CLIENT_SECRET` is blank, or deploy did not finish | Set both in Render Environment and redeploy. Check `/api/auth/providers`. |
| `redirect_uri_mismatch` from Google | Callback URL in Google Console does not exactly match the app URL | Use exactly `<APP_BASE_URL>/api/auth/google/callback`, with `https`, no trailing slash. |
| “state did not match” | Browser cookies blocked, or you switched domains mid-login | Clear cookies for the site, use one browser tab, and retry. |
| “Access blocked: app not verified” | OAuth app is still in Testing/unverified | Add yourself as a Test user, or publish/verify the OAuth app in Google Cloud. |
| Google sign-in works but no admin console | Email is not in `ADMIN_EMAILS` | Add the exact Google email in Render Environment and sign in again. |
| AI replies are slow or show fallback | Gemini free-tier rate limit or no key | Normal. The deterministic curriculum coach takes over. Add a free Gemini key if you want live replies. |
| First request after inactivity is slow | Render free service sleeps | Wait a few seconds; subsequent requests are fast. |
| Build fails in Render | Docker build dependency issue | Read the Render build log. The image runs `npm ci`, `pip install`, migrations, then seeding. |
| Custom domain breaks Google login | Callback URL still points to old domain | Update `APP_BASE_URL`, `CORS_ORIGINS`, and the Google authorized redirect URI, then redeploy. |

---

## 7. Custom domain later

1. Add the custom domain in Render.
2. Set `APP_BASE_URL` to `https://your-domain.com`.
3. Set `CORS_ORIGINS` to the same URL.
4. Add `https://your-domain.com/api/auth/google/callback` to Google **Authorized redirect URIs**.
5. Redeploy. Keep the old callback URI until the new one is verified if you want a safe transition.

---

## 8. Optional: local Docker test before pushing changes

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

Then open <http://localhost:8000>. Docker is not available in the current environment, so this is a verification step for a machine that has Docker.

---

## 9. Useful support files

- `render.yaml` — free Web Service blueprint.
- `Dockerfile` — single-origin production image.
- `docker-entrypoint.sh` — migrations and curriculum seeding.
- `.env.example` — every supported environment variable.
- `README.md` — local development and architecture notes.
