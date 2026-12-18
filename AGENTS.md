# Rules for AI coding assistants
Har task ke baad PLAN.md aur PROGRESS.md update karo aur commit karo.
## Project
Agricultural marketplace for farmers and buyers, with transporter handovers.
React + FastAPI + PostgreSQL, modular monolith. Learning and CV project.
## Source of truth (priority order)
PRD.md, DESIGN.md, ARCHITECTURE.md, DATABASE.md, API.md
## Do
- Follow the folder structure and reuse existing components.
- Write small functions; comment complex logic.
- Put business rules in services, not routers.
- Check ownership on every request.
- Handle loading, empty and error states.
- Add tests for orders, OTP and payments.
## Do not
- Change the tech stack or add libraries without asking.
- Change the schema without updating DATABASE.md and adding a migration.
- Rewrite or delete working code unless asked.
- Hardcode or log secrets, tokens or real OTPs (console SMS in local development is the only exception).
- Add price or profit advice, wallets or escrow.
## Workflow
Plan → code → test → short summary of changes. Build only the current PLAN.md task.
If a request conflicts with a source-of-truth file, stop and ask.
