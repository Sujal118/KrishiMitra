from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.modules.auth.dependencies import get_current_user
from app.modules.users.models import User
from app.modules.users.schemas import UpdateProfilePayload, UserProfileResponse
from app.modules.users.service import get_profile, update_profile

router = APIRouter(tags=["profile"])


@router.get("/me", response_model=UserProfileResponse)
def read_me(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> UserProfileResponse:
    """Return the authenticated user's own profile."""
    return get_profile(db, current_user)


@router.patch("/me", response_model=UserProfileResponse)
def patch_me(
    payload: UpdateProfilePayload,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> UserProfileResponse:
    """Update editable fields on the authenticated user's own profile."""
    return update_profile(db, current_user, payload)
