from fastapi import FastAPI

from app.core.errors import register_error_handlers

app = FastAPI(title="KrishiMitra API")
register_error_handlers(app)


@app.get("/health")
def health() -> dict[str, str]:
    """Return service health status."""
    return {"status": "ok"}
