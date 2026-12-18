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
from app.integrations.sms import get_sms_provider
from app.main import app
from app.modules.auth.models import OtpCode
from app.modules.auth.router import get_sms_dependency
from app.modules.auth.service import (
    ACCESS_TOKEN_EXPIRY_MINUTES,
    JWT_ALGORITHM,
    SIGNUP_TOKEN_EXPIRY_MINUTES,
    create_access_token,
    create_signup_token,
    hash_otp,
)
from app.modules.users.models import User


class FakeSmsProvider:
    """In-memory SMS spy used by tests so no real or console OTP is sent."""

    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []

    def send_otp(self, phone: str, code: str) -> None:
        self.sent.append((phone, code))


def _test_settings() -> Settings:
    return Settings(
        _env_file=None,
        environment="test",
        jwt_secret="test-jwt-secret-key-at-least-32-bytes",
        otp_secret="test-otp-secret-key-at-least-32-bytes",
        sms_provider="console",
    )


@pytest.fixture
def otp_env() -> Generator[tuple[TestClient, Session, FakeSmsProvider, Settings], None, None]:
    """Provide TestClient, rollback DB session, and FakeSmsProvider."""
    try:
        conn = engine.connect()
    except OperationalError:
        pytest.skip("PostgreSQL not reachable for OTP integration test")

    trans = conn.begin()
    db = Session(bind=conn, join_transaction_mode="create_savepoint")
    fake_sms = FakeSmsProvider()
    test_settings = _test_settings()

    def override_get_db() -> Generator[Session, None, None]:
        yield db

    def override_get_settings() -> Settings:
        return test_settings

    def override_get_sms() -> FakeSmsProvider:
        return fake_sms

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_settings] = override_get_settings
    app.dependency_overrides[get_sms_dependency] = override_get_sms

    try:
        with TestClient(app) as client:
            yield client, db, fake_sms, test_settings
    finally:
        app.dependency_overrides.clear()
        db.close()
        trans.rollback()
        conn.close()


def test_console_sms_provider_blocked_in_production() -> None:
    """Console SMS provider must raise in production so OTPs are never logged."""
    prod_settings = Settings(
        _env_file=None,
        environment="production",
        sms_provider="console",
    )
    with pytest.raises(RuntimeError, match="disabled in production"):
        get_sms_provider(prod_settings)


def test_jwt_helpers_use_expected_expiries() -> None:
    """Verify access_token (15 min) and signup_token (10 min) JWT claims."""
    settings = _test_settings()
    user = User(
        phone="+910000008001",
        name="Ramesh",
        role="farmer",
        state="Maharashtra",
        district="Nashik",
        locality="Niphad",
    )
    access_claims = jwt.decode(
        create_access_token(user, settings),
        settings.jwt_secret,
        algorithms=[JWT_ALGORITHM],
    )
    assert access_claims["type"] == "access"
    assert access_claims["role"] == "farmer"
    assert access_claims["exp"] - access_claims["iat"] == ACCESS_TOKEN_EXPIRY_MINUTES * 60

    signup_claims = jwt.decode(
        create_signup_token("+910000008002", settings),
        settings.jwt_secret,
        algorithms=[JWT_ALGORITHM],
    )
    assert signup_claims["type"] == "signup"
    assert signup_claims["phone"] == "+910000008002"
    assert signup_claims["exp"] - signup_claims["iat"] == SIGNUP_TOKEN_EXPIRY_MINUTES * 60


def test_otp_request_invalid_phone_returns_422(
    otp_env: tuple[TestClient, Session, FakeSmsProvider, Settings],
) -> None:
    """Reject phone numbers not matching +91XXXXXXXXXX format."""
    client, _db, fake_sms, _settings = otp_env
    response = client.post("/api/v1/auth/otp/request", json={"phone": "9876543210"})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert fake_sms.sent == []


def test_otp_stored_hashed_and_new_user_gets_signup_token(
    otp_env: tuple[TestClient, Session, FakeSmsProvider, Settings],
) -> None:
    """Valid OTP for new phone stores HMAC hash and returns signup_token."""
    client, db, fake_sms, settings = otp_env
    phone = "+910000008101"

    req = client.post("/api/v1/auth/otp/request", json={"phone": phone})
    assert req.status_code == 200
    assert req.json() == {"expires_in": 300}
    assert len(fake_sms.sent) == 1
    sent_phone, code = fake_sms.sent[0]
    assert sent_phone == phone
    assert len(code) == 6 and code.isdigit()

    otp_row = db.scalar(select(OtpCode).where(OtpCode.phone == phone))
    assert otp_row is not None
    assert otp_row.code_hash != code
    assert otp_row.code_hash == hash_otp(phone, code, settings.otp_secret)

    verify = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": code})
    assert verify.status_code == 200
    body = verify.json()
    assert body["is_new"] is True
    claims = jwt.decode(
        body["signup_token"],
        settings.jwt_secret,
        algorithms=[JWT_ALGORITHM],
    )
    assert claims["phone"] == phone
    assert claims["type"] == "signup"


def test_otp_verify_existing_user_gets_access_token(
    otp_env: tuple[TestClient, Session, FakeSmsProvider, Settings],
) -> None:
    """Valid OTP for an existing user returns a 15-minute access_token."""
    client, db, fake_sms, settings = otp_env
    phone = "+910000008102"
    user = User(
        phone=phone,
        name="Ramesh",
        role="farmer",
        state="Maharashtra",
        district="Nashik",
        locality="Niphad",
    )
    db.add(user)
    db.commit()

    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    _sent_phone, code = fake_sms.sent[0]

    verify = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": code})
    assert verify.status_code == 200
    body = verify.json()
    assert body["is_new"] is False
    claims = jwt.decode(
        body["access_token"],
        settings.jwt_secret,
        algorithms=[JWT_ALGORITHM],
    )
    assert claims["sub"] == str(user.id)
    assert claims["role"] == "farmer"
    assert claims["type"] == "access"


def test_otp_wrong_code_returns_400(
    otp_env: tuple[TestClient, Session, FakeSmsProvider, Settings],
) -> None:
    """Wrong OTP returns 400 BAD_REQUEST in standard error format."""
    client, _db, fake_sms, _settings = otp_env
    phone = "+910000008103"

    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    _sent_phone, code = fake_sms.sent[0]
    wrong_code = "000000" if code != "000000" else "999999"

    verify = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": wrong_code})
    assert verify.status_code == 400
    assert verify.json()["error"]["code"] == "BAD_REQUEST"


def test_otp_expired_returns_410(
    otp_env: tuple[TestClient, Session, FakeSmsProvider, Settings],
) -> None:
    """Expired OTP returns 410 EXPIRED in standard error format."""
    client, db, fake_sms, _settings = otp_env
    phone = "+910000008104"

    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    _sent_phone, code = fake_sms.sent[0]

    otp_row = db.scalar(select(OtpCode).where(OtpCode.phone == phone))
    assert otp_row is not None
    otp_row.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    db.commit()

    verify = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": code})
    assert verify.status_code == 410
    assert verify.json()["error"]["code"] == "EXPIRED"


def test_otp_blocked_after_5_wrong_attempts(
    otp_env: tuple[TestClient, Session, FakeSmsProvider, Settings],
) -> None:
    """5 wrong attempts block the OTP with 429 even if the right code is sent later."""
    client, _db, fake_sms, _settings = otp_env
    phone = "+910000008105"

    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    _sent_phone, code = fake_sms.sent[0]
    wrong_code = "000000" if code != "000000" else "999999"

    for _ in range(4):
        res = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": wrong_code})
        assert res.status_code == 400

    blocked = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": wrong_code})
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "RATE_LIMITED"

    after_block = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": code})
    assert after_block.status_code == 429
    assert after_block.json()["error"]["code"] == "RATE_LIMITED"


def test_otp_fourth_request_in_10_minutes_returns_429(
    otp_env: tuple[TestClient, Session, FakeSmsProvider, Settings],
) -> None:
    """Rate limit allows 3 OTP requests per phone per 10 minutes."""
    client, _db, fake_sms, _settings = otp_env
    phone = "+910000008106"

    for _ in range(3):
        res = client.post("/api/v1/auth/otp/request", json={"phone": phone})
        assert res.status_code == 200

    fourth = client.post("/api/v1/auth/otp/request", json={"phone": phone})
    assert fourth.status_code == 429
    assert fourth.json()["error"]["code"] == "RATE_LIMITED"
    assert len(fake_sms.sent) == 3


def test_otp_cannot_be_reused(
    otp_env: tuple[TestClient, Session, FakeSmsProvider, Settings],
) -> None:
    """Consumed OTP cannot be used a second time."""
    client, _db, fake_sms, _settings = otp_env
    phone = "+910000008107"

    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    _sent_phone, code = fake_sms.sent[0]

    first = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": code})
    assert first.status_code == 200

    second = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": code})
    assert second.status_code == 400
    assert second.json()["error"]["code"] == "BAD_REQUEST"
