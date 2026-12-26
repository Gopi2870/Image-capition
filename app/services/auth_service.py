"""User authentication and profile management service."""

from typing import Any, Dict, Optional
from werkzeug.security import check_password_hash, generate_password_hash

from app.models.user import User
from app.repositories.user_repository import UserRepository


class AuthService:
    """Handles user registration, authentication, and profile updates."""

    def __init__(self, user_repo: Optional[UserRepository] = None) -> None:
        self.user_repo = user_repo or UserRepository()

    def register(self, username: str, email: str, password: str) -> User:
        """Register a new user with a hashed password."""
        if self.user_repo.get_by_username(username):
            raise ValueError(f"Username '{username}' is already taken.")
        if self.user_repo.get_by_email(email):
            raise ValueError(f"Email '{email}' is already registered.")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters.")
        return self.user_repo.create(
            username=username.strip(),
            email=email.strip().lower(),
            password_hash=generate_password_hash(password),
        )

    def authenticate(self, username: str, password: str) -> Optional[User]:
        """Verify username and password, returning the User if valid."""
        user = self.user_repo.get_by_username(username.strip())
        if user and check_password_hash(user.password_hash, password):
            return user
        return None

    def get_profile(self, username: str) -> Dict[str, Any]:
        """Return public profile data for a user."""
        user = self.user_repo.get_by_username(username.strip())
        if not user:
            raise KeyError(f"User '{username}' not found.")
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
        }
