from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.users.models import BuyerProfile, FarmerProfile, User
from app.modules.users.schemas import UpdateProfilePayload, UserProfileResponse


def get_profile(db: Session, user: User) -> UserProfileResponse:
    """Build profile response including role-specific profile fields."""
    farm_name: str | None = None
    buyer_type: str | None = None
    business_address: str | None = None
    gst_number: str | None = None

    if user.role == "farmer":
        farmer_profile = db.scalar(
            select(FarmerProfile).where(FarmerProfile.user_id == user.id)
        )
        if farmer_profile is not None:
            farm_name = farmer_profile.farm_name
    elif user.role == "buyer":
        buyer_profile = db.scalar(
            select(BuyerProfile).where(BuyerProfile.user_id == user.id)
        )
        if buyer_profile is not None:
            buyer_type = buyer_profile.buyer_type
            business_address = buyer_profile.business_address
            gst_number = buyer_profile.gst_number

    return UserProfileResponse(
        id=user.id,
        phone=user.phone,
        name=user.name,
        email=user.email,
        role=user.role,
        state=user.state,
        district=user.district,
        locality=user.locality,
        farm_name=farm_name,
        buyer_type=buyer_type,
        business_address=business_address,
        gst_number=gst_number,
    )


def update_profile(
    db: Session,
    user: User,
    payload: UpdateProfilePayload,
) -> UserProfileResponse:
    """Update mutable fields on the authenticated user's own profile."""
    provided = payload.model_fields_set

    for field in ("name", "email", "state", "district", "locality"):
        if field in provided:
            setattr(user, field, getattr(payload, field))

    if user.role == "farmer" and "farm_name" in provided:
        farmer_profile = db.scalar(
            select(FarmerProfile).where(FarmerProfile.user_id == user.id)
        )
        if farmer_profile is not None:
            farmer_profile.farm_name = payload.farm_name
        else:
            db.add(FarmerProfile(user_id=user.id, farm_name=payload.farm_name))

    if user.role == "buyer" and (
        {"buyer_type", "business_address", "gst_number"} & provided
    ):
        buyer_profile = db.scalar(
            select(BuyerProfile).where(BuyerProfile.user_id == user.id)
        )
        if buyer_profile is not None:
            if "buyer_type" in provided and payload.buyer_type is not None:
                buyer_profile.buyer_type = payload.buyer_type
            if "business_address" in provided:
                buyer_profile.business_address = payload.business_address
            if "gst_number" in provided:
                buyer_profile.gst_number = payload.gst_number

    db.commit()
    db.refresh(user)
    return get_profile(db, user)
