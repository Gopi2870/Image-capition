"""Repository for ImageMetadata model operations."""

from typing import Optional

from app.extensions import db
from app.models.image import ImageMetadata
from app.repositories.base import BaseRepository


class ImageRepository(BaseRepository[ImageMetadata]):
    """Data access layer for ImageMetadata entities."""

    def __init__(self) -> None:
        super().__init__(ImageMetadata)

    def get_by_filename(self, filename: str) -> Optional[ImageMetadata]:
        """Find image metadata by filename."""
        return (
            db.session.query(ImageMetadata)
            .filter(ImageMetadata.filename == filename)
            .first()
        )
