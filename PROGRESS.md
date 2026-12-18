# Progress / Handoff

New AI agent: read this file first, then AGENTS.md and PLAN.md. Run `git log -10` and `git status`.
Update this file after **every** task and commit it.

## Current status
- Phase: Phase 2 (Auth)
- Current task: Phase 2, Task 3 done (next: Phase 2, Task 4)
- Last updated: 2026-12-19

## Done
- [x] Phase 1, Task 1: Scaffold FastAPI with `/health` (`backend/app/main.py`, `backend/tests/test_health.py`, `backend/requirements.txt`)
- [x] Phase 1, Task 2: Scaffold React app (`frontend/src`, `frontend/package.json`, `frontend/vite.config.ts`, `frontend/vitest.config.ts`, `frontend/src/App.test.tsx`)
- [x] Phase 1, Task 3: Connect PostgreSQL and Alembic (`backend/app/core/config.py`, `backend/app/core/db.py`, `backend/alembic/`, `backend/scripts/check_db.py`) — DB connection OK (`python scripts/check_db.py` and `alembic upgrade head` both passed)
- [x] Phase 1, Task 4: Standard API error format (`backend/app/core/errors.py`, `backend/tests/test_errors.py`) and `DESIGN.md` theme tokens + demo (`frontend/src/styles/theme.css`, `frontend/src/index.css`, `frontend/src/App.tsx`)
- [x] Phase 2, Task 1: Users and OTP models + Alembic migration `9ee26eb8c5ce` (`users`, `farmer_profiles`, `buyer_profiles`, `otp_codes`, `refresh_tokens`) with offline & live DB constraint tests
- [x] Phase 2, Task 2: OTP request & verify API (`POST /api/v1/auth/otp/request`, `POST /api/v1/auth/otp/verify`), HMAC hashing, rate limiting, attempt blocking, JWT helpers (`pyjwt`), SMS integration layer (console disabled in production), and tests (`backend/tests/test_auth_otp.py`)
- [x] Phase 2, Task 3: Added `POST /api/v1/auth/register`, `GET /api/v1/me`, `PATCH /api/v1/me`, `CORS_ORIGINS` middleware, plus React login/OTP, profile setup, and profile view/edit screens with in-memory token storage, Toast, auth redirect, and tests

## Next steps
1. PLAN.md, Phase 2, Task 4

## In progress / unfinished
- None

## Decisions made
- Stack: React + FastAPI + PostgreSQL (modular monolith)
- Login: mobile OTP only, no passwords
- Payment: direct between users; the app records status only
- Group orders and transporter accounts are V2
- [add new decisions here with date]

## Known bugs / issues
- None

## How to run
- Backend: `cd backend` then `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload`
- Frontend: `cd frontend` then `npm run dev`
- Tests: Backend: `cd backend` then `.\.venv\Scripts\python.exe -m pytest`; Frontend: `cd frontend` then `npm test`

## Notes for the next agent
- Do only the next task. Ask before changing the schema, the API, or the stack.
- Keep DATABASE.md and API.md in sync with the code.
