# Architecture
Source: PRD.md, DESIGN.md. Style: **modular monolith**.
## Stack
| Part | Choice | Reason |
|---|---|---|
| Frontend | React, TypeScript, Vite, Tailwind | Popular and fast |
| Server state | TanStack Query | Caching, loading and error states |
| Backend | FastAPI, Pydantic | Validation and API docs |
| ORM | SQLAlchemy 2, Alembic | Mature, with migrations |
| Database | PostgreSQL | Transactions and relations |
| Chat push | FastAPI WebSockets | Built in |
| Files | Cloudinary | Easy uploads |
| Jobs | BackgroundTasks; Redis + Celery later | Keep MVP simple |
| Hosting | Vercel, Render, managed PostgreSQL | Simple deploys |
## Folder structure
```
project/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/        # config, db, security, errors
│   │   ├── modules/     # auth, users, listings, requirements,
│   │   │                # chat, orders, handovers, payments
│   │   │                # each: router, schemas, service, models
│   │   └── integrations/ # sms, storage
│   ├── alembic/
│   ├── tests/
│   └── requirements.txt
├── frontend/src/  # api, components, features, pages, hooks, styles
├── .env.example
└── *.md
```
## Data flow
React → REST `/api/v1` → router → service (rules) → SQLAlchemy → PostgreSQL.
Chat: message is saved through REST, then pushed over WebSocket. On reconnect the client refetches.
Third parties are called only from `integrations/`.
## State and errors
TanStack Query for server data; React context for the logged-in user; local state for forms. Services raise typed errors; one handler returns the standard format in API.md.
## Key decisions
- Lock the listing row (`SELECT ... FOR UPDATE`) while accepting an offer, to prevent overselling.
- `Idempotency-Key` on offer acceptance.
- One order has many order_items, so group orders fit later.
## Conventions
Python: snake_case, PascalCase classes, ruff. TypeScript: camelCase, PascalCase components, ESLint and Prettier.
## Environment variables
Backend: `DATABASE_URL`, `JWT_SECRET`, `OTP_SECRET`, `CORS_ORIGINS`, `SMS_PROVIDER`, `SMS_API_KEY`, `CLOUDINARY_URL`, `FRONTEND_URL`. Frontend: `VITE_API_URL`, `VITE_WS_URL`.
## Scalability
Paginate lists, index filters, resize images. In-memory WebSocket connections work for one server instance; add Redis pub/sub before running several.
