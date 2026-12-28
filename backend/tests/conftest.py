"""Shared pytest fixtures. pytest loads this file automatically, before any test."""
import os

# ---------------------------------------------------------------------------
# 1. Point the app at the TEST database BEFORE anything imports app.core.config.
#    Environment variables beat values in .env, so this override always wins.
#    Tests delete every row after each test - they must never touch real data.
# ---------------------------------------------------------------------------
from dotenv import dotenv_values

_env_file = dotenv_values(os.path.join(os.path.dirname(__file__), "..", ".env"))
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL") or _env_file.get(
    "TEST_DATABASE_URL", "postgresql://shiro:shiro_dev_password@localhost:5432/shiro_test"
)

if not TEST_DATABASE_URL.rsplit("?", 1)[0].endswith("_test"):
    raise RuntimeError(
        f"Refusing to run tests: TEST_DATABASE_URL must end in a database name ending "
        f"with _test (got {TEST_DATABASE_URL!r}). Tests delete data!"
    )

os.environ["DATABASE_URL"] = TEST_DATABASE_URL
os.environ["ENVIRONMENT"] = "test"
# Week 3: a fixed, fake signing key for tests (never your real one).
os.environ["SECRET_KEY"] = "test-secret-key-for-pytest-only-0123456789abcdef"

# ---------------------------------------------------------------------------
# 2. Now it is safe to import the app.
# ---------------------------------------------------------------------------
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlmodel import Session, SQLModel  # noqa: E402

import app.models  # noqa: E402,F401 (registers every table)
from app.core.db import engine  # noqa: E402
from app.main import app  # noqa: E402
from tests.helpers import login, signup  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def create_test_tables():
    """Build all tables once per test run, drop them at the end."""
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)
    yield
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(autouse=True)
def empty_tables_after_each_test():
    """Every test starts with empty tables, so tests cannot affect each other."""
    yield
    with engine.begin() as connection:
        # Children before parents, so foreign keys (from Week 8) never complain.
        for table in reversed(SQLModel.metadata.sorted_tables):
            connection.execute(table.delete())


@pytest.fixture
def session():
    with Session(engine) as db_session:
        yield db_session


@pytest.fixture
def client():
    # TestClient calls the app directly in memory - no server needs to be running.
    with TestClient(app) as test_client:
        yield test_client

# ---------------------------------------------------------------------------
# Week 3: fixtures for auth tests
# ---------------------------------------------------------------------------
@pytest.fixture
def registered_user(client):
    """A user that already exists. Returns the signup response JSON."""
    response = signup(client)
    assert response.status_code == 201, response.json()
    return response.json()


@pytest.fixture
def auth_headers(client, registered_user):
    """Headers that make requests as the registered user."""
    token = login(client).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}