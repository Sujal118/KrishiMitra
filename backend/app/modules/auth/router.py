from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.db import get_db
from app.integrations.sms import SmsProvider, get_sms_provider
from app.modules.auth.schemas import (
    OtpRequestPayload,
    OtpRequestResponse,
    OtpVerifyExistingUserResponse,
    OtpVerifyNewUserResponse,
    OtpVerifyPayload,
)
from app.modules.auth.service import request_otp, verify_otp

router = APIRouter(prefix="/auth", tags=["auth"])


def get_sms_dependency(
    settings: Annotated[Settings, Depends(get_settings)],
) -> SmsProvider:
    """Resolve the SMS provider dependency from application settings."""
    return get_sms_provider(settings)


@router.post("/otp/request", response_model=OtpRequestResponse)
def otp_request(
    payload: OtpRequestPayload,
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    sms_provider: Annotated[SmsProvider, Depends(get_sms_dependency)],
) -> dict[str, int]:
    """Send a 6-digit login OTP to the provided +91 phone number."""
    return request_otp(db, payload.phone, settings, sms_provider)


@router.post(
    "/otp/verify",
    response_model=OtpVerifyExistingUserResponse | OtpVerifyNewUserResponse,
)
def otp_verify(
    payload: OtpVerifyPayload,
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, str | bool]:
    """Verify a login OTP and return an access token or signup token."""
    return verify_otp(db, payload.phone, payload.code, settings)
