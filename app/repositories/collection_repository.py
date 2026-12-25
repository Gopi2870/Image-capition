"""Repository for Collection model operations."""

from typing import Optional

from app.extensions import db
from app.models.collection import Collection
from app.repositories.base import BaseRepository


class CollectionRepository(BaseRepository[Collection]):
    """Data access layer for Collection entities."""

    def __init__(self) -> None:
        super().__init__(Collection)

    def get_by_name(self, name: str) -> Optional[Collection]:
        """Find a collection by name."""
        return db.session.query(Collection).filter(Collection.name == name).first()
