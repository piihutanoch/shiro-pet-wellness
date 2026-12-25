"""Database connection: one engine for the whole app, one session per request."""
from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, create_engine

from app.core.config import settings

# The engine owns a pool of open connections and hands them out as needed.
# pool_pre_ping checks a connection is still alive before using it - hosted
# databases (Neon) close idle connections, and this avoids "connection closed" errors.
engine = create_engine(settings.database_url, pool_pre_ping=True)


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency: open a session for one request, always close it after."""
    with Session(engine) as session:
        yield session


# Write `session: SessionDep` in an endpoint to receive a session.
SessionDep = Annotated[Session, Depends(get_session)]