import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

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


class RegisterPayload(BaseModel):
    """Request body for POST /api/v1/auth/register."""

    signup_token: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    role: Literal["farmer", "buyer"]
    state: str = Field(..., min_length=1)
    district: str = Field(..., min_length=1)
    locality: str = Field(..., min_length=1)
    email: str | None = None
    farm_name: str | None = None
    buyer_type: str | None = None
    business_address: str | None = None
    gst_number: str | None = None

    @field_validator("name", "state", "district", "locality")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("field cannot be empty")
        return cleaned

    @field_validator("email", "farm_name", "buyer_type", "business_address", "gst_number")
    @classmethod
    def strip_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None

    @model_validator(mode="after")
    def require_buyer_type_for_buyers(self) -> "RegisterPayload":
        if self.role == "buyer" and not self.buyer_type:
            raise ValueError("buyer_type is required when role is buyer")
        return self


class RegisterResponse(BaseModel):
    """Response body for POST /api/v1/auth/register."""

    access_token: str
