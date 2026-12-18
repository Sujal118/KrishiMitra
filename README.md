# Agricultural Marketplace
Farmers and buyers negotiate directly and track orders with OTP handovers.
**Status:** planning; no application code yet.
![Screenshot placeholder](docs/screenshot.png)
## Features (planned MVP)
Listings, buyer requirements, chat and offers, orders, transporter details, pickup/delivery OTP, payment status.
## Stack
React, TypeScript, Vite, Tailwind, FastAPI, SQLAlchemy, Alembic, PostgreSQL, Cloudinary.
## Quick start
Planned steps are in SETUP.md. Commands work only after the project is scaffolded.
## Environment variables
| Name | Purpose | Example |
|---|---|---|
| DATABASE_URL | Database | postgresql+psycopg://postgres:password@localhost:5432/agri |
| JWT_SECRET | Sign tokens | long-random-value |
| OTP_SECRET | Hash OTPs | another-random-value |
| CORS_ORIGINS | Allowed frontend | http://localhost:5173 |
| FRONTEND_URL | Handover links | http://localhost:5173 |
| SMS_PROVIDER | console or provider | console |
| SMS_API_KEY | SMS key | empty locally |
| CLOUDINARY_URL | Uploads | cloudinary://key:secret@cloud |
| VITE_API_URL | API base | http://localhost:8000/api/v1 |
| VITE_WS_URL | WebSocket | ws://localhost:8000/api/v1/ws |
## Structure
See ARCHITECTURE.md.
## Scripts (planned)
dev: `uvicorn app.main:app --reload`, `npm run dev`. build: `npm run build`. test: `pytest`. lint: `ruff check .`, `npm run lint`.
## Contributing and license
Use a branch and pull request with tests. License: not chosen yet.
