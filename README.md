# Studix

Student learning platform with a Vite frontend and FastAPI backend.

## Repository layout

- `Frontend/` — Vite-served Studix web application.
- `Backend/` — FastAPI API, authentication, profile, dashboard, and AI endpoints.

## Run locally

### Backend (PowerShell)

```powershell
cd Backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Set a unique SECRET_KEY and any optional service keys in .env
uvicorn app.main:app --reload
```

API docs: `http://127.0.0.1:8000/docs`. SQLite is used locally by default.

### Frontend (second terminal)

```powershell
cd Frontend
npm install
Copy-Item .env.example .env
npm run dev
```

The frontend defaults to `http://127.0.0.1:8000` when `VITE_API_BASE_URL` is not set.

## Deploy on Vercel

Create **two Vercel projects** from this repository:

1. Frontend project: set Root Directory to `Frontend`; framework preset `Vite`; add `VITE_API_BASE_URL` with the deployed backend URL (for example `https://your-backend.vercel.app`).
2. Backend project: set Root Directory to `Backend`; add `DATABASE_URL`, `SECRET_KEY`, `FRONTEND_ORIGINS`, and (if AI features are needed) `GEMINI_API_KEY`. `FRONTEND_ORIGINS` must contain the exact deployed frontend origin, without a trailing slash.

Use PostgreSQL (for example Neon) for production. Do not use SQLite on Vercel because serverless file storage is ephemeral. The backend automatically selects the installed `psycopg` 3 driver for standard `postgresql://` and `postgres://` URLs.

`DATABASE_URL` and `SECRET_KEY` are secrets: add them only in Vercel Environment Variables. Never commit `.env` files or paste credentials into GitHub.

## Notes

- Signup sends name, age, education, optional school, email, and password, matching the backend registration schema.
- Passwords must include at least 8 characters, uppercase and lowercase letters, a number, and a special character.
- The frontend's learning activity is currently stored in browser local storage; account/profile and subjects are stored by the backend.
