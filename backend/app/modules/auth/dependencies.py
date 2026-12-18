from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.db import get_db
from app.core.errors import AppError
from app.modules.auth.service import decode_access_token
from app.modules.users.models import User


def get_current_user(
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    authorization: Annotated[str | None, Header()] = None,
) -> User:
    """Authenticate a request from an Authorization Bearer access token."""
    if not authorization or not authorization.startswith("Bearer "):
        raise AppError(
            code="UNAUTHORIZED",
            message="Authentication required",
            status_code=401,
        )

    token = authorization[len("Bearer ") :].strip()
    if not token:
        raise AppError(
            code="UNAUTHORIZED",
            message="Authentication required",
            status_code=401,
        )

    user_id = decode_access_token(token, settings)
    user = db.scalar(
        select(User).where(
            User.id == user_id,
            User.is_active.is_(True),
            User.deleted_at.is_(None),
        )
    )
    if user is None:
        raise AppError(
            code="UNAUTHORIZED",
            message="Authentication required",
            status_code=401,
        )
    return user
