import uuid

from pydantic import BaseModel, field_validator


class UserProfileResponse(BaseModel):
    """Profile response for GET /api/v1/me and PATCH /api/v1/me."""

    id: uuid.UUID
    phone: str
    name: str
    email: str | None = None
    role: str
    state: str
    district: str
    locality: str
    farm_name: str | None = None
    buyer_type: str | None = None
    business_address: str | None = None
    gst_number: str | None = None


class UpdateProfilePayload(BaseModel):
    """Partial update payload for PATCH /api/v1/me."""

    name: str | None = None
    email: str | None = None
    state: str | None = None
    district: str | None = None
    locality: str | None = None
    farm_name: str | None = None
    buyer_type: str | None = None
    business_address: str | None = None
    gst_number: str | None = None

    @field_validator("name", "state", "district", "locality", "buyer_type")
    @classmethod
    def reject_blank_required_fields(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("field cannot be empty")
        return cleaned

    @field_validator("email", "farm_name", "business_address", "gst_number")
    @classmethod
    def strip_optional_fields(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None
