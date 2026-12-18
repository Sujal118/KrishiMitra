# Setup
**Note:** there is no code yet. These are planned commands; test them after scaffolding.
## Prerequisites
Git, Python 3.12+, Node.js 22.12+, PostgreSQL 16+.
## Install
```bash
git clone <your-repo-url> agri && cd agri
cd backend
python -m venv .venv          # use python3 on Mac/Linux if needed
source .venv/bin/activate     # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp ../.env.example .env       # Windows: copy ..\.env.example .env
```
requirements.txt: fastapi, uvicorn[standard], sqlalchemy, alembic, psycopg[binary], pydantic-settings, pyjwt, python-multipart, cloudinary, pytest, httpx, ruff. Pin versions when installing.
Fill `.env` using the table in README.md.
## Database
```bash
createdb -U postgres agri
alembic upgrade head
python -m app.seed
```
If `createdb` is not found on Windows, create `agri` in pgAdmin.
## Run
```bash
uvicorn app.main:app --reload     # http://localhost:8000/docs
# new terminal
cd frontend && npm install && npm run dev   # http://localhost:5173
```
Create `frontend/.env` with VITE_API_URL and VITE_WS_URL.
## Test
`pytest` in backend; `npm test` in frontend.
## Common errors
| Error | Fix |
|---|---|
| ModuleNotFoundError: app | Run from `backend/` |
| Package not found | Activate the venv and reinstall |
| PowerShell blocks activation | `Set-ExecutionPolicy -Scope Process RemoteSigned` |
| Database connection refused | Start PostgreSQL; check port 5432 |
| Password authentication failed | Fix DATABASE_URL |
| Relation does not exist | `alembic upgrade head` |
| Port already in use | `--port 8001` and update VITE URLs |
| CORS error | Add frontend origin to CORS_ORIGINS |
| Env change ignored | Restart the server |
