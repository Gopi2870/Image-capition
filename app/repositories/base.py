"""Generic base repository for SQLAlchemy models."""

from typing import Any, Generic, Optional, Type, TypeVar

from app.extensions import db

T = TypeVar("T")


class BaseRepository(Generic[T]):
    """Generic CRUD repository for SQLAlchemy models."""

    def __init__(self, model: Type[T]) -> None:
        self.model = model

    def get_by_id(self, entity_id: Any) -> Optional[T]:
        """Return a single record by primary key."""
        return db.session.get(self.model, entity_id)

    def get_all(self, limit: int = 100, offset: int = 0) -> list[T]:
        """Return a paginated list of records."""
        return db.session.query(self.model).offset(offset).limit(limit).all()

    def create(self, **kwargs: Any) -> T:
        """Create and persist a new record."""
        instance = self.model(**kwargs)
        db.session.add(instance)
        db.session.commit()
        return instance

    def update(self, instance: T, **kwargs: Any) -> T:
        """Update fields on an existing record and commit."""
        for key, value in kwargs.items():
            if hasattr(instance, key):
                setattr(instance, key, value)
        db.session.commit()
        return instance

    def delete(self, instance: T) -> None:
        """Delete a record and commit."""
        db.session.delete(instance)
        db.session.commit()

    def count(self) -> int:
        """Return total number of records."""
        return db.session.query(self.model).count()
