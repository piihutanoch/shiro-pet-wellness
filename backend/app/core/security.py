"""Password hashing and JWT access tokens. Nothing in here touches the database."""
import uuid
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

# Argon2id with the library's recommended settings (memory-hard, salted).
password_hasher = PasswordHash.recommended()

# Hash of a throwaway password. Login checks against it when the email does not
# exist, so "unknown email" takes as long as "wrong password" (no timing leak).
DUMMY_HASH = password_hasher.hash("dummy-password-used-only-for-timing")


def hash_password(password: str) -> str:
    """'hunter22' -> '$argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>'"""
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Hash the attempt with the salt stored inside password_hash and compare."""
    return password_hasher.verify(password, password_hash)


def create_access_token(public_id: uuid.UUID, expires_delta: timedelta | None = None) -> str:
    """Make a signed token that says "this is user <public_id>" until it expires.

    We put the PUBLIC id in the token, never the internal integer id: the token
    is readable by anyone who has it, and the integer id must stay private.
    """
    now = datetime.now(timezone.utc)
    lifetime = expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": str(public_id),  # subject: who the token is about (JWT wants a string)
        "iat": now,  # issued at
        "exp": now + lifetime,  # expiry: PyJWT rejects the token after this time
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def read_access_token(token: str) -> uuid.UUID | None:
    """Return the public_id inside a valid token, or None if the token is bad.

    "Bad" covers: wrong signature (forged or tampered), expired, malformed,
    or a missing / non-UUID "sub" claim.
    """
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.jwt_algorithm],  # never let the token choose
            options={"require": ["exp", "sub"]},
        )
        return uuid.UUID(payload["sub"])
    except (jwt.InvalidTokenError, ValueError):
        return None