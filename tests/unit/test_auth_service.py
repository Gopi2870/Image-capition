"""Unit tests for AuthService."""

import pytest

from app.extensions import db
from app.services.auth_service import AuthService


@pytest.fixture(autouse=True)
def _setup_db(app):
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


def test_register_authenticate_and_profile(app):
    """AuthService should register, authenticate, and return user profiles."""
    with app.app_context():
        auth = AuthService()
        user = auth.register("alice", "alice@example.com", "secret123")
        assert user.id is not None

        assert auth.authenticate("alice", "secret123") is not None
        assert auth.authenticate("alice", "wrongpass") is None

        profile = auth.get_profile("alice")
        assert profile["email"] == "alice@example.com"


def test_register_duplicate_or_short_password(app):
    """AuthService should reject duplicate usernames/emails and short passwords."""
    with app.app_context():
        auth = AuthService()
        auth.register("bob", "bob@example.com", "secret123")

        with pytest.raises(ValueError):
            auth.register("bob", "bob2@example.com", "secret123")
        with pytest.raises(ValueError):
            auth.register("bob2", "bob2@example.com", "123")
