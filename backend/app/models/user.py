"""The `users` table."""
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, text
from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(SQLModel, table=True):
    __tablename__ = "users"

    # INTERNAL id: a plain number (1, 2, 3...) for fast links between tables
    # (pets.owner_id, posts.author_id...). Never sent outside the backend.
    id: int | None = Field(default=None, primary_key=True)

    # PUBLIC id: a random UUID. Used in login tokens and anything the outside
    # world sees, so nobody can guess other users' ids or count our users.
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        unique=True,
        index=True,
        sa_column_kwargs={"server_default": text("gen_random_uuid()")},
        nullable=False,
    )

    # Unique handle like "pihu". Format rules are checked at signup.
    # Lowercase only, so "Pihu" and "pihu" can't both exist.
    handle: str = Field(max_length=30, unique=True, index=True)

    # Stored lowercase. unique + index = fast lookups and no duplicate accounts.
    email: str = Field(max_length=320, unique=True, index=True)

    # The argon2 hash of the password - never the password itself.
    password_hash: str = Field(max_length=255)

    display_name: str = Field(max_length=50)

    # Timezone-aware timestamp, filled in by Python or by the database.
    created_at: datetime = Field(
        default_factory=utc_now,
        sa_type=DateTime(timezone=True),  # type: ignore[call-overload]
        sa_column_kwargs={"server_default": text("now()")},
        nullable=False,
    )

   