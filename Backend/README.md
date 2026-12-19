# Studix Backend — Final Package

FastAPI backend for the supplied Studix frontend.

## Features

- Account registration with validation and unique email enforcement
- Login with JWT access tokens
- Authenticated user profile (`GET /api/auth/me`)
- Update name, age, education/class and institution (`PATCH /api/auth/me`)
- Save multiple fields and subjects (`GET/POST /api/auth/onboarding`)
- Add/remove subjects by saving the updated subject list
- Change password with current-password verification
- Forgot/reset password with expiring, single-use reset tokens
- Optional SMTP email delivery for password reset
- Gemini-powered AI Mentor, quiz generation, concept visualizer and weekly planner
- Dashboard profile/subject endpoint
- SQLite by default; PostgreSQL supported through `DATABASE_URL`
- Swagger API documentation at `/docs`

## Setup (Windows PowerShell)

1. Extract this ZIP into `E:\Study\Hackathons\Studix\backend`.
2. Open a terminal in that `backend` folder.
3. Create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

4. Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

5. Create `.env`:

```powershell
Copy-Item .env.example .env
```

6. Open `.env` and set a strong `SECRET_KEY` and your `GEMINI_API_KEY`.
   - Get the Gemini key from Google AI Studio.
   - Never put the Gemini key in frontend code or commit `.env` to Git.
   - Keep `DEBUG=true` only for local development.

7. Start the API:

```powershell
uvicorn app.main:app --reload
```

API runs at `http://127.0.0.1:8000`; docs at `http://127.0.0.1:8000/docs`.

## Connect frontend

The supplied HTML currently has `API_BASE` set to the old hosted backend:
`https://studix-rho.vercel.app`

For local integration, change it to:

```js
const API_BASE = "http://127.0.0.1:8000";
```

Your Vite frontend must also be opened at an allowed origin such as `http://localhost:5173`.

## API routes

### Auth
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `PATCH /api/auth/me`
- `GET /api/auth/onboarding`
- `POST /api/auth/onboarding`
- `POST /api/auth/change-password`
- `POST /api/auth/forgot-password`
- `POST /api/auth/reset-password`

### AI (JWT required)
- `POST /api/ai/mentor` — `{ "message": "...", "history": [] }`
- `POST /api/ai/quiz` — `{ "topic": "...", "count": 5, "level": "beginner" }`
- `POST /api/ai/visualize` — `{ "topic": "...", "level": "beginner" }`
- `POST /api/ai/planner` — `{ "subjects": ["..."], "days": [0,1,2], "hours_per_day": 2, "weak_subjects": [] }`

### Dashboard
- `GET /api/dashboard`

## Forgot password behaviour

- If SMTP is configured, a reset token is emailed to the registered address.
- For local testing only, when `DEBUG=true` and SMTP is not configured, the response includes `development_reset_token`. Use that with `POST /api/auth/reset-password`.
- In production, set `DEBUG=false` and configure SMTP. The public response does not reveal whether an email exists.

## Important integration notes

1. Your frontend's `forgotPwd()` currently only displays a "not available yet" toast. The backend route is implemented, but the frontend needs a small follow-up wiring change to call it and show the reset-token form.
2. The frontend stores dashboard learning activity, quiz scores, streaks and planner sessions in browser localStorage (`sx4`). This backend stores the account/profile/subjects and provides a dashboard profile endpoint. To make learning activity sync across devices, add progress endpoints and connect the frontend to them in a later integration pass.
3. Password update is wired to `/api/auth/change-password` in the profile version. Password reset route is available as above.
4. Gemini API calls require a valid API key and may be subject to free-tier quotas/model availability.
5. Use a managed PostgreSQL database and HTTPS before public deployment. SQLite is suitable for local development only.
