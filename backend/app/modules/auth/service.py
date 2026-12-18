import hashlib
import hmac
import secrets
import uuid
from datetime import UTC, datetime, timedelta

import jwt
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import AppError
from app.integrations.sms import SmsProvider
from app.modules.auth.models import OtpCode
from app.modules.auth.schemas import RegisterPayload
from app.modules.users.models import BuyerProfile, FarmerProfile, User

OTP_EXPIRY_SECONDS = 300
OTP_RATE_LIMIT_WINDOW_MINUTES = 10
OTP_MAX_REQUESTS_PER_WINDOW = 3
OTP_MAX_ATTEMPTS = 5
ACCESS_TOKEN_EXPIRY_MINUTES = 15
SIGNUP_TOKEN_EXPIRY_MINUTES = 10
JWT_ALGORITHM = "HS256"


def _utc_now() -> datetime:
    return datetime.now(UTC)


def generate_otp_code() -> str:
    """Generate a cryptographically random 6-digit numeric OTP."""
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_otp(phone: str, code: str, otp_secret: str) -> str:
    """Compute an HMAC-SHA256 digest for an OTP bound to a phone number."""
    message = f"{phone}:{code}".encode()
    key = otp_secret.encode("utf-8")
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def create_access_token(user: User, settings: Settings) -> str:
    """Sign a 15-minute access JWT for an authenticated user."""
    now = _utc_now()
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=ACCESS_TOKEN_EXPIRY_MINUTES)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=JWT_ALGORITHM)


def create_signup_token(phone: str, settings: Settings) -> str:
    """Sign a 10-minute signup JWT for a verified new phone number."""
    now = _utc_now()
    payload = {
        "sub": phone,
        "phone": phone,
        "type": "signup",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=SIGNUP_TOKEN_EXPIRY_MINUTES)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=JWT_ALGORITHM)


def decode_signup_token(token: str, settings: Settings) -> str:
    """Validate a signup JWT and return the verified phone number."""
    try:
        claims = jwt.decode(token, settings.jwt_secret, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError as exc:
        raise AppError(
            code="UNAUTHORIZED",
            message="Invalid or expired signup token",
            status_code=401,
        ) from exc

    phone = claims.get("phone")
    if claims.get("type") != "signup" or not isinstance(phone, str) or not phone:
        raise AppError(
            code="UNAUTHORIZED",
            message="Invalid signup token",
            status_code=401,
        )
    return phone


def decode_access_token(token: str, settings: Settings) -> uuid.UUID:
    """Validate an access JWT and return the authenticated user's UUID."""
    try:
        claims = jwt.decode(token, settings.jwt_secret, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError as exc:
        raise AppError(
            code="UNAUTHORIZED",
            message="Invalid or expired access token",
            status_code=401,
        ) from exc

    sub = claims.get("sub")
    if claims.get("type") != "access" or not isinstance(sub, str):
        raise AppError(
            code="UNAUTHORIZED",
            message="Invalid access token",
            status_code=401,
        )
    try:
        return uuid.UUID(sub)
    except ValueError as exc:
        raise AppError(
            code="UNAUTHORIZED",
            message="Invalid access token",
            status_code=401,
        ) from exc


def request_otp(
    db: Session,
    phone: str,
    settings: Settings,
    sms_provider: SmsProvider,
) -> dict[str, int]:
    """Enforce rate limit, store hashed OTP, and send code via SMS provider."""
    now = _utc_now()
    window_start = now - timedelta(minutes=OTP_RATE_LIMIT_WINDOW_MINUTES)

    recent_count = db.scalar(
        select(func.count())
        .select_from(OtpCode)
        .where(OtpCode.phone == phone, OtpCode.created_at >= window_start)
    )
    if (recent_count or 0) >= OTP_MAX_REQUESTS_PER_WINDOW:
        raise AppError(
            code="RATE_LIMITED",
            message="Too many OTP requests. Please try again later.",
            status_code=429,
        )

    code = generate_otp_code()
    otp = OtpCode(
        phone=phone,
        code_hash=hash_otp(phone, code, settings.otp_secret),
        expires_at=now + timedelta(seconds=OTP_EXPIRY_SECONDS),
        attempts=0,
    )
    db.add(otp)
    db.commit()

    sms_provider.send_otp(phone, code)
    return {"expires_in": OTP_EXPIRY_SECONDS}


def verify_otp(
    db: Session,
    phone: str,
    code: str,
    settings: Settings,
) -> dict[str, str | bool]:
    """Verify the latest OTP for a phone number and issue access or signup JWT."""
    now = _utc_now()
    otp = db.scalar(
        select(OtpCode)
        .where(OtpCode.phone == phone)
        .order_by(OtpCode.created_at.desc())
        .limit(1)
    )
    if otp is None:
        raise AppError(
            code="BAD_REQUEST",
            message="Invalid OTP code",
            status_code=400,
        )

    if otp.consumed_at is not None:
        raise AppError(
            code="BAD_REQUEST",
            message="OTP has already been used",
            status_code=400,
        )

    if otp.attempts >= OTP_MAX_ATTEMPTS:
        raise AppError(
            code="RATE_LIMITED",
            message="Too many invalid OTP attempts. Request a new OTP.",
            status_code=429,
        )

    expires_at = otp.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at <= now:
        raise AppError(
            code="EXPIRED",
            message="OTP has expired",
            status_code=410,
        )

    expected_hash = hash_otp(phone, code, settings.otp_secret)
    if not hmac.compare_digest(otp.code_hash, expected_hash):
        otp.attempts += 1
        db.commit()
        if otp.attempts >= OTP_MAX_ATTEMPTS:
            raise AppError(
                code="RATE_LIMITED",
                message="Too many invalid OTP attempts. Request a new OTP.",
                status_code=429,
            )
        raise AppError(
            code="BAD_REQUEST",
            message="Invalid OTP code",
            status_code=400,
        )

    otp.consumed_at = now
    db.commit()

    user = db.scalar(
        select(User).where(User.phone == phone, User.deleted_at.is_(None))
    )
    if user is None:
        return {
            "signup_token": create_signup_token(phone, settings),
            "is_new": True,
        }

    return {
        "access_token": create_access_token(user, settings),
        "is_new": False,
    }


def register_user(
    db: Session,
    payload: RegisterPayload,
    settings: Settings,
) -> dict[str, str]:
    """Create a new farmer or buyer user and role profile from a signup token."""
    phone = decode_signup_token(payload.signup_token, settings)

    existing = db.scalar(select(User).where(User.phone == phone))
    if existing is not None:
        raise AppError(
            code="CONFLICT",
            message="Phone number is already registered",
            status_code=409,
        )

    user = User(
        phone=phone,
        name=payload.name,
        email=payload.email,
        role=payload.role,
        state=payload.state,
        district=payload.district,
        locality=payload.locality,
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise AppError(
            code="CONFLICT",
            message="Phone number is already registered",
            status_code=409,
        ) from exc

    if payload.role == "farmer":
        db.add(FarmerProfile(user_id=user.id, farm_name=payload.farm_name))
    else:
        db.add(
            BuyerProfile(
                user_id=user.id,
                buyer_type=payload.buyer_type or "",
                business_address=payload.business_address,
                gst_number=payload.gst_number,
            )
        )

    db.commit()
    return {"access_token": create_access_token(user, settings)}
