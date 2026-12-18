# Debugging
## Copy this prompt
My project is broken. Do not guess or rewrite large parts.
Error/logs: [PASTE] | Doing: [STEPS] | Expected: [EXPECTED] | Actual: [ACTUAL]
1. Read the error and related files; explain simply.
2. Rank the 3 likeliest causes.
3. Show how to confirm the top cause before changing anything.
4. Propose the smallest fix, showing changed lines only.
5. Explain why it broke and how to prevent it.
Check ARCHITECTURE.md, DATABASE.md and API.md. Stay within the bug's scope. Ask if unsure.
## Quick checks
| Symptom | Check |
|---|---|
| 401 | Token expired or header missing |
| 403 | Role and ownership |
| 422 | Response details and Pydantic schema |
| 500 | Backend traceback |
| CORS | CORS_ORIGINS |
| Chat silent | WebSocket ticket and URL |
| DB error | Migration and DATABASE_URL |
Remove OTPs, tokens and phone numbers before sharing logs.
