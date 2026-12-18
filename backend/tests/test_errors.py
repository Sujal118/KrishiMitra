from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

from app.core.errors import AppError, register_error_handlers
from app.main import app


class _SamplePayload(BaseModel):
    quantity: int = Field(gt=0)


def _create_test_app() -> FastAPI:
    test_app = FastAPI()
    register_error_handlers(test_app)

    @test_app.post("/validate")
    def validate_sample(payload: _SamplePayload) -> dict[str, int]:
        return {"quantity": payload.quantity}

    @test_app.get("/app-error")
    def raise_app_error() -> None:
        raise AppError(
            code="CONFLICT",
            message="Offer already accepted",
            status_code=409,
            details=[{"field": "offer_id"}],
        )

    @test_app.get("/boom")
    def raise_unexpected() -> None:
        raise RuntimeError("secret-internal-detail")

    return test_app


def test_not_found_uses_standard_error_format() -> None:
    """Verify 404 responses on the main app follow API.md format."""
    client = TestClient(app)
    response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "NOT_FOUND",
            "message": "Not Found",
            "details": [],
        }
    }


def test_validation_error_uses_standard_error_format() -> None:
    """Verify 422 validation errors return VALIDATION_ERROR with details."""
    client = TestClient(_create_test_app())
    response = client.post("/validate", json={"quantity": -5})
    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert isinstance(body["error"]["message"], str)
    assert len(body["error"]["details"]) == 1
    assert body["error"]["details"][0]["field"] == "body.quantity"


def test_app_error_uses_standard_error_format() -> None:
    """Verify AppError responses preserve status code, code, message, details."""
    client = TestClient(_create_test_app())
    response = client.get("/app-error")
    assert response.status_code == 409
    assert response.json() == {
        "error": {
            "code": "CONFLICT",
            "message": "Offer already accepted",
            "details": [{"field": "offer_id"}],
        }
    }


def test_unexpected_error_returns_500_without_leaking_details() -> None:
    """Verify unexpected exceptions return generic 500 SERVER_ERROR JSON."""
    client = TestClient(_create_test_app(), raise_server_exceptions=False)
    response = client.get("/boom")
    assert response.status_code == 500
    assert response.json() == {
        "error": {
            "code": "SERVER_ERROR",
            "message": "Internal server error",
            "details": [],
        }
    }
    assert "secret-internal-detail" not in response.text
