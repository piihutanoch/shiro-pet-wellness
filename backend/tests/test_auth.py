"""Tests for POST /api/auth/signup and POST /api/auth/login."""
import uuid

from sqlmodel import select

from app.models import User
from tests.helpers import PASSWORD, login, signup


def error_fields(response):
    return [d["field"] for d in response.json()["error"]["details"]]


# ---------- signup: what comes back ----------


def test_signup_creates_user(client):
    response = signup(client, email="Pihu@Example.com", handle=" Pihu ", display_name="  Pihu  ")
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "pihu@example.com"  # lowercased
    assert body["handle"] == "pihu"  # trimmed + lowercased
    assert body["display_name"] == "Pihu"  # trimmed
    uuid.UUID(body["public_id"])  # a real UUID (raises if not)
    assert "created_at" in body


def test_signup_never_returns_secrets_or_internal_id(client):
    body = signup(client).json()
    for secret in ("id", "password", "password_hash"):
        assert secret not in body


def test_signup_stores_a_hash_not_the_password(client, session):
    signup(client)
    user = session.exec(select(User)).one()
    assert user.password_hash != PASSWORD
    assert user.password_hash.startswith("$argon2id$")


# ---------- signup: conflicts (409) ----------


def test_duplicate_email_is_rejected(client):
    signup(client, email="pihu@example.com", handle="pihu")
    response = signup(client, email="PIHU@example.com", handle="other")  # same email, other case
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "email_taken"


def test_duplicate_handle_is_rejected(client):
    signup(client, email="one@example.com", handle="pihu")
    response = signup(client, email="two@example.com", handle="PIHU")  # same handle, other case
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "handle_taken"


# ---------- signup: validation (422) ----------


def test_invalid_email_uses_the_standard_error_format(client):
    response = signup(client, email="not-an-email")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert error_fields(response) == ["email"]


def test_bad_handles_are_rejected(client):
    for handle in ["ab", "1pihu", "_pihu", "pi hu", "pihu!", "a" * 21]:
        response = signup(client, handle=handle)
        assert response.status_code == 422, handle
        assert "handle" in error_fields(response), handle


def test_password_rules(client):
    cases = {
        "Qz7#mK": "at least 8 characters",  # too short
        "Qz7#mKp2vLQz7#mKp2vLx": "at most 20 characters",  # too long
        "Qz7#mK p2vL": "spaces",
        "qz7#mkp2vl": "uppercase",
        "Qz#mKpXvLw": "number",
        "Qz7mKp2vLw": "< _ @ # *",
    }
    for password, expected in cases.items():
        response = signup(client, password=password)
        assert response.status_code == 422, password
        message = response.json()["error"]["details"][0]["message"]
        assert expected in message, (password, message)


def test_weak_password_is_rejected_by_strength_check(client):
    response = signup(client, password="Password@1")  # follows every rule, but very common
    assert response.status_code == 422
    assert "less predictable" in response.json()["error"]["details"][0]["message"]


def test_blank_display_name_is_rejected(client):
    assert signup(client, display_name="   ").status_code == 422


# ---------- login ----------


def test_login_with_email_returns_a_bearer_token(client, registered_user):
    response = login(client, username="pihu@example.com")
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"].count(".") == 2  # header.payload.signature


def test_login_with_handle_works(client, registered_user):
    assert login(client, username="pihu").status_code == 200


def test_login_is_case_insensitive(client, registered_user):
    assert login(client, username="PIHU@EXAMPLE.COM").status_code == 200
    assert login(client, username="  Pihu ").status_code == 200


def test_wrong_password_gives_401(client, registered_user):
    response = login(client, password="Wrong#Pass9x")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_credentials"


def test_unknown_account_gives_the_same_401(client, registered_user):
    wrong_password = login(client, password="Wrong#Pass9x").json()
    for username in ["nobody@example.com", "nobody"]:
        response = login(client, username=username)
        assert response.status_code == 401
        assert response.json() == wrong_password  # identical: reveals nothing