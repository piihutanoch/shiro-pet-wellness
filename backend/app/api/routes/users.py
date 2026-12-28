"""Endpoints about the signed-in user."""
from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.core.db import SessionDep
from app.models import User
from app.schemas.user import UserMe, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserMe)
def read_me(current_user: CurrentUser) -> User:
    # get_current_user already checked the token and loaded the user.
    return current_user


@router.patch("/me", response_model=UserMe)
def update_me(payload: UserUpdate, current_user: CurrentUser, session: SessionDep) -> User:
    # exclude_unset: only fields the client actually SENT (PATCH = partial update).
    changes = payload.model_dump(exclude_unset=True)

    # "display_name": null means "no change" - the column can't be empty.
    if changes.get("display_name") is None:
        changes.pop("display_name", None)

    for field, value in changes.items():
        setattr(current_user, field, value)

    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    return current_user