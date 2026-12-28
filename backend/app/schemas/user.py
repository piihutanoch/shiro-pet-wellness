"""Shapes of JSON going in and out of the user/auth endpoints.

These are NOT tables. Keeping them apart from app/models means the API can
never accidentally send password_hash or the internal id, and the table can
change without silently changing the API.
"""
import re
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, ValidationInfo, field_validator
from zxcvbn import zxcvbn

# Handle: starts with a letter, then letters, numbers or underscores (3-20 total).
HANDLE_PATTERN = re.compile(r"^[a-z][a-z0-9_]{2,19}$")

# At least one of these must appear in every password.
PASSWORD_SPECIALS = "<_@#*"

# zxcvbn score (0-4) a password needs. 3 = "safely unguessable".
MIN_PASSWORD_SCORE = 3


def _strip(value: object) -> object:
    return value.strip() if isinstance(value, str) else value


class UserCreate(BaseModel):
    """Body of POST /api/auth/signup."""

    # Order matters: email and handle are checked before password,
    # so the password check can compare against them.
    email: EmailStr
    handle: str
    password: str = Field(min_length=8, max_length=20)
    display_name: str = Field(min_length=1, max_length=50)

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        # "Pihu@Example.com" and "pihu@example.com" are the same account.
        return value.lower()

    @field_validator("handle", mode="before")
    @classmethod
    def normalise_handle(cls, value: object) -> object:
        # " Pihu " -> "pihu" before the rules are checked.
        return value.strip().lower() if isinstance(value, str) else value

    @field_validator("handle")
    @classmethod
    def handle_rules(cls, value: str) -> str:
        if not HANDLE_PATTERN.match(value):
            raise ValueError(
                "Handle must be 3-20 characters: letters, numbers or _, starting with a letter."
            )
        return value

    @field_validator("display_name", mode="before")
    @classmethod
    def strip_display_name(cls, value: object) -> object:
        # mode="before" runs BEFORE min_length, so "   " becomes "" and is rejected.
        return _strip(value)

    @field_validator("password")
    @classmethod
    def password_rules(cls, value: str, info: ValidationInfo) -> str:
        # Length (8-20) is already checked by Field(...) above.
        if any(ch.isspace() for ch in value):
            raise ValueError("Password must not contain spaces.")
        if not any(ch.isupper() for ch in value):
            raise ValueError("Password must contain at least one uppercase letter.")
        if not any(ch.isdigit() for ch in value):
            raise ValueError("Password must contain at least one number.")
        if not any(ch in PASSWORD_SPECIALS for ch in value):
            raise ValueError("Password must contain at least one of these: < _ @ # *")

        # Strength check: penalise passwords built from the user's own details.
        own_details = [info.data.get("email"), info.data.get("handle")]
        result = zxcvbn(value, user_inputs=[d for d in own_details if d])
        if result["score"] < MIN_PASSWORD_SCORE:
            hint = result["feedback"]["warning"] or "This password is too easy to guess."
            raise ValueError(f"{hint} Try making it less predictable.")
        return value


class UserUpdate(BaseModel):
    """Body of PATCH /api/users/me. Every field is optional: send only what changes."""

    display_name: str | None = Field(default=None, min_length=1, max_length=50)

    @field_validator("display_name", mode="before")
    @classmethod
    def strip_display_name(cls, value: object) -> object:
        return _strip(value)


class UserMe(BaseModel):
    """What a signed-in user sees about THEMSELVES.

    public_id is the only id that leaves the API; the internal integer id and
    password_hash are not in this class, so they can never be sent.
    """

    model_config = ConfigDict(from_attributes=True)  # read from a User object

    public_id: uuid.UUID
    handle: str
    email: str
    display_name: str
    created_at: datetime


class Token(BaseModel):
    """Body returned by POST /api/auth/login (OAuth2 standard names)."""

    access_token: str
    token_type: str = "bearer"