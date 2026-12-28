"""Reusable dependencies for endpoints."""
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import select

from app.core.db import SessionDep
from app.core.errors import AppError
from app.core.security import read_access_token
from app.models import User

# Reads "Authorization: Bearer <token>" from the request.
# If the header is missing it answers 401 by itself.
# tokenUrl tells the /docs "Authorize" button where to log in.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    session: SessionDep,
    token: Annotated[str, Depends(oauth2_scheme)],
) -> User:
    invalid = AppError(
        401,
        "invalid_token",
        "Your session is invalid or has expired. Please log in again.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    public_id = read_access_token(token)
    if public_id is None:
        raise invalid

    # The token carries the PUBLIC id, so we look the user up by public_id.
    user = session.exec(select(User).where(User.public_id == public_id)).first()
    if user is None:  # valid token, but the account no longer exists
        raise invalid
    return user


# Write `current_user: CurrentUser` in an endpoint to require login.
CurrentUser = Annotated[User, Depends(get_current_user)]