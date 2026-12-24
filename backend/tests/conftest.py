"""Shared pytest fixtures. pytest loads this file automatically."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    # TestClient calls the app directly in memory - no server needs to be running.
    with TestClient(app) as test_client:
        yield test_client