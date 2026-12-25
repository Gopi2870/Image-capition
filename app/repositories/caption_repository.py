"""Repository for CaptionHistory model operations."""

from app.extensions import db
from app.models.caption import CaptionHistory
from app.repositories.base import BaseRepository


class CaptionRepository(BaseRepository[CaptionHistory]):
    """Data access layer for CaptionHistory entities."""

    def __init__(self) -> None:
        super().__init__(CaptionHistory)

    def get_favorites(self, limit: int = 50) -> list[CaptionHistory]:
        """Return favorite caption records."""
        return (
            db.session.query(CaptionHistory)
            .filter(CaptionHistory.is_favorite.is_(True))
            .limit(limit)
            .all()
        )

    def search_by_text(self, query: str, limit: int = 50) -> list[CaptionHistory]:
        """Search captions by substring match."""
        pattern = f"%{query}%"
        return (
            db.session.query(CaptionHistory)
            .filter(CaptionHistory.caption.ilike(pattern))
            .limit(limit)
            .all()
        )
