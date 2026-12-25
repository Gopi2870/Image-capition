"""Repository for User model operations."""

from typing import Optional

from app.extensions import db
from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Data access layer for User entities."""

    def __init__(self) -> None:
        super().__init__(User)

    def get_by_username(self, username: str) -> Optional[User]:
        """Find a user by username."""
        return db.session.query(User).filter(User.username == username).first()

    def get_by_email(self, email: str) -> Optional[User]:
        """Find a user by email address."""
        return db.session.query(User).filter(User.email == email).first()
