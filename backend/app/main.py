from fastapi import FastAPI

from app.core.errors import register_error_handlers
from app.modules.auth.router import router as auth_router

app = FastAPI(title="KrishiMitra API")
register_error_handlers(app)
app.include_router(auth_router, prefix="/api/v1")


@app.get("/health")
def health() -> dict[str, str]:
    """Return service health status."""
    return {"status": "ok"}
