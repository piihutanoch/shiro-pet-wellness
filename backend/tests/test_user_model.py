import uuid

import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.models import User


def make_user(handle="pihu", email="pihu@example.com"):
    return User(handle=handle, email=email, password_hash="fake-hash", display_name="Pihu")


def test_user_round_trip(session):
    user = make_user()
    session.add(user)
    session.commit()
    session.refresh(user)  # reload id, public_id and created_at from the database

    assert user.id is not None
    assert isinstance(user.public_id, uuid.UUID)
    assert user.created_at is not None

    found = session.exec(select(User).where(User.handle == "pihu")).one()
    assert found.email == "pihu@example.com"


def test_each_user_gets_a_different_public_id(session):
    first, second = make_user(), make_user(handle="other", email="other@example.com")
    session.add_all([first, second])
    session.commit()
    assert first.public_id != second.public_id


def test_email_must_be_unique(session):
    session.add(make_user(handle="one"))
    session.commit()
    session.add(make_user(handle="two"))  # same email, different handle
    with pytest.raises(IntegrityError):
        session.commit()


def test_handle_must_be_unique(session):
    session.add(make_user(email="a@example.com"))
    session.commit()
    session.add(make_user(email="b@example.com"))  # same handle, different email
    with pytest.raises(IntegrityError):
        session.commit()