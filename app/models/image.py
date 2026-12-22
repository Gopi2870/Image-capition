"""Image metadata database model."""

from datetime import datetime, timezone
from app.extensions import db


class ImageMetadata(db.Model):
    """Stores technical metadata for uploaded images."""

    __tablename__ = "image_metadata"

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    width = db.Column(db.Integer, nullable=False)
    height = db.Column(db.Integer, nullable=False)
    image_format = db.Column(db.String(32), nullable=False)
    file_size_bytes = db.Column(db.Integer, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    def to_dict(self) -> dict:
        """Serialize metadata to a dictionary."""
        return {
            "id": self.id,
            "filename": self.filename,
            "width": self.width,
            "height": self.height,
            "image_format": self.image_format,
            "file_size_bytes": self.file_size_bytes,
            "created_at": self.created_at.isoformat(),
        }
