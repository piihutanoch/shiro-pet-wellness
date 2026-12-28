"""Tests for GET and PATCH /api/users/me."""
import uuid
from datetime import timedelta

from app.core.security import create_access_token
from tests.helpers import login

# ---------- GET /me ----------


def test_me_without_token_gives_401(client):
    response = client.get("/api/users/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_with_token_returns_the_user(client, auth_headers, registered_user):
    response = client.get("/api/users/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == registered_user


def test_token_from_handle_login_works_on_me(client, registered_user):
    token = login(client, username="pihu").json()["access_token"]
    response = client.get("/api/users/me", headers={"Authorization": f"Bearer {token}"})
    assert response.json()["public_id"] == registered_user["public_id"]


def test_me_with_garbage_token_gives_401(client):
    response = client.get("/api/users/me", headers={"Authorization": "Bearer abc.def.ghi"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_token"


def test_me_with_expired_token_gives_401(client, registered_user):
    public_id = uuid.UUID(registered_user["public_id"])
    expired = create_access_token(public_id, expires_delta=timedelta(minutes=-1))
    response = client.get("/api/users/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401


def test_token_for_unknown_user_gives_401(client):
    token = create_access_token(uuid.uuid4())  # valid signature, no such user
    response = client.get("/api/users/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_unknown_url_uses_the_standard_error_format(client):
    response = client.get("/api/does-not-exist")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


# ---------- PATCH /me ----------


def test_patch_me_changes_display_name(client, auth_headers):
    response = client.patch("/api/users/me", headers=auth_headers, json={"display_name": " Pihu T "})
    assert response.status_code == 200
    assert response.json()["display_name"] == "Pihu T"
    # ...and the change was really saved:
    assert client.get("/api/users/me", headers=auth_headers).json()["display_name"] == "Pihu T"


def test_patch_me_with_empty_body_changes_nothing(client, auth_headers, registered_user):
    response = client.patch("/api/users/me", headers=auth_headers, json={})
    assert response.status_code == 200
    assert response.json()["display_name"] == registered_user["display_name"]


def test_patch_me_with_null_changes_nothing(client, auth_headers, registered_user):
    response = client.patch("/api/users/me", headers=auth_headers, json={"display_name": None})
    assert response.status_code == 200
    assert response.json()["display_name"] == registered_user["display_name"]


def test_patch_me_rejects_blank_display_name(client, auth_headers):
    response = client.patch("/api/users/me", headers=auth_headers, json={"display_name": "   "})
    assert response.status_code == 422


def test_patch_me_cannot_change_email_or_handle(client, auth_headers, registered_user):
    response = client.patch(
        "/api/users/me",
        headers=auth_headers,
        json={"email": "hacker@example.com", "handle": "hacker"},
    )
    assert response.json()["email"] == registered_user["email"]
    assert response.json()["handle"] == registered_user["handle"]


def test_patch_me_without_token_gives_401(client):
    assert client.patch("/api/users/me", json={"display_name": "X"}).status_code == 401