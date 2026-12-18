from collections.abc import Generator
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.db import engine, get_db
from app.main import app
from app.modules.auth.service import (
    JWT_ALGORITHM,
    create_access_token,
    create_signup_token,
)
from app.modules.users.models import BuyerProfile, FarmerProfile, User


def _test_settings() -> Settings:
    return Settings(
        _env_file=None,
        environment="test",
        jwt_secret="test-jwt-secret-key-at-least-32-bytes",
        otp_secret="test-otp-secret-key-at-least-32-bytes",
    )


@pytest.fixture
def api_env() -> Generator[tuple[TestClient, Session, Settings], None, None]:
    """Provide TestClient with a rolled-back PostgreSQL session."""
    try:
        conn = engine.connect()
    except OperationalError:
        pytest.skip("PostgreSQL not reachable for register/me integration test")

    trans = conn.begin()
    db = Session(bind=conn, join_transaction_mode="create_savepoint")
    test_settings = _test_settings()

    def override_get_db() -> Generator[Session, None, None]:
        yield db

    def override_get_settings() -> Settings:
        return test_settings

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_settings] = override_get_settings

    try:
        with TestClient(app) as client:
            yield client, db, test_settings
    finally:
        app.dependency_overrides.clear()
        db.close()
        trans.rollback()
        conn.close()


def test_register_farmer_happy_path(
    api_env: tuple[TestClient, Session, Settings],
) -> None:
    """Registering a farmer creates users and farmer_profiles rows."""
    client, db, settings = api_env
    phone = "+910000007101"
    signup_token = create_signup_token(phone, settings)

    response = client.post(
        "/api/v1/auth/register",
        json={
            "signup_token": signup_token,
            "name": "Ramesh",
            "role": "farmer",
            "state": "Maharashtra",
            "district": "Nashik",
            "locality": "Niphad",
            "farm_name": "Green Valley Farm",
        },
    )
    assert response.status_code == 201
    token = response.json()["access_token"]
    assert isinstance(token, str)

    user = db.scalar(select(User).where(User.phone == phone))
    assert user is not None
    assert user.role == "farmer"
    profile = db.scalar(select(FarmerProfile).where(FarmerProfile.user_id == user.id))
    assert profile is not None
    assert profile.farm_name == "Green Valley Farm"


def test_register_buyer_happy_path(
    api_env: tuple[TestClient, Session, Settings],
) -> None:
    """Registering a buyer creates users and buyer_profiles rows."""
    client, db, settings = api_env
    phone = "+910000007102"
    signup_token = create_signup_token(phone, settings)

    response = client.post(
        "/api/v1/auth/register",
        json={
            "signup_token": signup_token,
            "name": "Priya",
            "role": "buyer",
            "state": "Maharashtra",
            "district": "Pune",
            "locality": "Market Yard",
            "buyer_type": "wholesaler",
        },
    )
    assert response.status_code == 201

    user = db.scalar(select(User).where(User.phone == phone))
    assert user is not None
    assert user.role == "buyer"
    profile = db.scalar(select(BuyerProfile).where(BuyerProfile.user_id == user.id))
    assert profile is not None
    assert profile.buyer_type == "wholesaler"


def test_register_duplicate_phone_returns_409(
    api_env: tuple[TestClient, Session, Settings],
) -> None:
    """Duplicate phone registration returns 409 CONFLICT."""
    client, db, settings = api_env
    phone = "+910000007103"
    db.add(
        User(
            phone=phone,
            name="Existing",
            role="farmer",
            state="Maharashtra",
            district="Nashik",
            locality="Niphad",
        )
    )
    db.commit()

    response = client.post(
        "/api/v1/auth/register",
        json={
            "signup_token": create_signup_token(phone, settings),
            "name": "Duplicate",
            "role": "farmer",
            "state": "Maharashtra",
            "district": "Nashik",
            "locality": "Niphad",
        },
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CONFLICT"


def test_register_rejects_transporter_and_admin_roles(
    api_env: tuple[TestClient, Session, Settings],
) -> None:
    """Only farmer and buyer roles are allowed during registration."""
    client, _db, settings = api_env
    for bad_role in ("transporter", "admin"):
        response = client.post(
            "/api/v1/auth/register",
            json={
                "signup_token": create_signup_token("+910000007104", settings),
                "name": "Test",
                "role": bad_role,
                "state": "Maharashtra",
                "district": "Pune",
                "locality": "Shivajinagar",
            },
        )
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_register_invalid_signup_token_returns_401(
    api_env: tuple[TestClient, Session, Settings],
) -> None:
    """Invalid or expired signup_token returns 401 UNAUTHORIZED."""
    client, _db, settings = api_env
    expired_token = jwt.encode(
        {
            "sub": "+910000007105",
            "phone": "+910000007105",
            "type": "signup",
            "exp": int((datetime.now(UTC) - timedelta(seconds=5)).timestamp()),
        },
        settings.jwt_secret,
        algorithm=JWT_ALGORITHM,
    )

    for bad_token in ("not-a-jwt", expired_token):
        response = client.post(
            "/api/v1/auth/register",
            json={
                "signup_token": bad_token,
                "name": "Ramesh",
                "role": "farmer",
                "state": "Maharashtra",
                "district": "Nashik",
                "locality": "Niphad",
            },
        )
        assert response.status_code == 401
        assert response.json()["error"]["code"] == "UNAUTHORIZED"


def test_me_without_token_returns_401() -> None:
    """GET /api/v1/me and PATCH /api/v1/me require Bearer token."""
    client = TestClient(app)
    get_res = client.get("/api/v1/me")
    assert get_res.status_code == 401
    assert get_res.json()["error"]["code"] == "UNAUTHORIZED"

    patch_res = client.patch("/api/v1/me", json={"district": "Pune"})
    assert patch_res.status_code == 401
    assert patch_res.json()["error"]["code"] == "UNAUTHORIZED"


def test_get_and_patch_me_updates_own_profile(
    api_env: tuple[TestClient, Session, Settings],
) -> None:
    """Authenticated user can view and edit own profile via /api/v1/me."""
    client, db, settings = api_env
    user = User(
        phone="+910000007106",
        name="Ramesh",
        role="farmer",
        state="Maharashtra",
        district="Nashik",
        locality="Niphad",
    )
    db.add(user)
    db.flush()
    db.add(FarmerProfile(user_id=user.id, farm_name="Old Farm"))
    db.commit()

    headers = {"Authorization": f"Bearer {create_access_token(user, settings)}"}
    get_res = client.get("/api/v1/me", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["district"] == "Nashik"
    assert get_res.json()["farm_name"] == "Old Farm"

    patch_res = client.patch(
        "/api/v1/me",
        headers=headers,
        json={"district": "Pune", "farm_name": "New Farm"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["district"] == "Pune"
    assert patch_res.json()["farm_name"] == "New Farm"
