import re

from pydantic import BaseModel, Field, field_validator

PHONE_PATTERN = re.compile(r"^\+91[0-9]{10}$")
OTP_PATTERN = re.compile(r"^[0-9]{6}$")


class OtpRequestPayload(BaseModel):
    """Request body for POST /api/v1/auth/otp/request."""

    phone: str = Field(..., examples=["+910000000001"])

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        cleaned = value.strip()
        if not PHONE_PATTERN.match(cleaned):
            raise ValueError("phone must be in +91XXXXXXXXXX format")
        return cleaned


class OtpRequestResponse(BaseModel):
    """Response body for POST /api/v1/auth/otp/request."""

    expires_in: int


class OtpVerifyPayload(BaseModel):
    """Request body for POST /api/v1/auth/otp/verify."""

    phone: str = Field(..., examples=["+910000000001"])
    code: str = Field(..., examples=["123456"])

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        cleaned = value.strip()
        if not PHONE_PATTERN.match(cleaned):
            raise ValueError("phone must be in +91XXXXXXXXXX format")
        return cleaned

    @field_validator("code")
    @classmethod
    def validate_code(cls, value: str) -> str:
        cleaned = value.strip()
        if not OTP_PATTERN.match(cleaned):
            raise ValueError("code must be exactly 6 digits")
        return cleaned


class OtpVerifyExistingUserResponse(BaseModel):
    """Response when OTP verification succeeds for an existing user."""

    access_token: str
    is_new: bool = False


class OtpVerifyNewUserResponse(BaseModel):
    """Response when OTP verification succeeds for a new phone number."""

    signup_token: str
    is_new: bool = True
