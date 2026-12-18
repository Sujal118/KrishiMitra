# Progress / Handoff

New AI agent: read this file first, then AGENTS.md and PLAN.md. Run `git log -10` and `git status`.
Update this file after **every** task and commit it.

## Current status
- Phase: Phase 1 (Foundation)
- Current task: Phase 1, Task 1 done (next: Phase 1, Task 2)
- Last updated: 2026-12-18

## Done
- [x] Phase 1, Task 1: Scaffold FastAPI with `/health` (`backend/app/main.py`, `backend/tests/test_health.py`, `backend/requirements.txt`)

## Next steps
1. PLAN.md, Phase 1, Task 2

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
- Frontend: [command, fill in after setup]
- Tests: `cd backend` then `.\.venv\Scripts\python.exe -m pytest`

## Notes for the next agent
- Do only the next task. Ask before changing the schema, the API, or the stack.
- Keep DATABASE.md and API.md in sync with the code.
