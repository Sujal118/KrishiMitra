from fastapi import FastAPI

app = FastAPI(title="KrishiMitra API")


@app.get("/health")
def health() -> dict[str, str]:
    """Return service health status."""
    return {"status": "ok"}
