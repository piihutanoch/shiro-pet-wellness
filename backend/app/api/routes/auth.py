"""POST /api/auth/signup and POST /api/auth/login."""
from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.core.db import SessionDep
from app.core.errors import AppError
from app.core.security import DUMMY_HASH, create_access_token, hash_password, verify_password
from app.models import User
from app.schemas.user import Token, UserCreate, UserMe

router = APIRouter(prefix="/auth", tags=["auth"])


def email_taken() -> AppError:
    return AppError(409, "email_taken", "An account with this email already exists.")


def handle_taken() -> AppError:
    return AppError(409, "handle_taken", "This handle is already taken.")


def invalid_credentials() -> AppError:
    # Same message for "no such account" and "wrong password": never reveal
    # which emails or handles have accounts.
    return AppError(
        401,
        "invalid_credentials",
        "Incorrect email/handle or password.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def find_conflict(session: SessionDep, email: str, handle: str) -> AppError | None:
    """Return the right 409 error if the email or handle is already used."""
    if session.exec(select(User).where(User.email == email)).first():
        return email_taken()
    if session.exec(select(User).where(User.handle == handle)).first():
        return handle_taken()
    return None


@router.post("/signup", status_code=status.HTTP_201_CREATED, response_model=UserMe)
def signup(payload: UserCreate, session: SessionDep) -> User:
    # Friendly early check...
    conflict = find_conflict(session, payload.email, payload.handle)
    if conflict:
        raise conflict

    user = User(
        email=payload.email,
        handle=payload.handle,
        password_hash=hash_password(payload.password),
        display_name=payload.display_name,
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        # ...and the unique indexes as the real guarantee: two signups with the
        # same email or handle at the same instant can both pass the check above.
        session.rollback()
        raise find_conflict(session, payload.email, payload.handle) or email_taken()
    session.refresh(user)
    return user  # response_model=UserMe drops id and password_hash


@router.post("/login", response_model=Token)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: SessionDep,
) -> Token:
    # OAuth2 calls the field "username". In Shiro it can be an email OR a handle.
    # Handles can never contain "@", so "@" means email, otherwise handle.
    identifier = form.username.strip().lower()
    if "@" in identifier:
        query = select(User).where(User.email == identifier)
    else:
        query = select(User).where(User.handle == identifier)
    user = session.exec(query).first()

    if user is None:
        verify_password(form.password, DUMMY_HASH)  # same timing as a real check
        raise invalid_credentials()
    if not verify_password(form.password, user.password_hash):
        raise invalid_credentials()

    return Token(access_token=create_access_token(user.public_id))