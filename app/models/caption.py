"""Caption history database model."""

from datetime import datetime, timezone
from app.extensions import db


class CaptionHistory(db.Model):
    """Stores generated captions, hashtags, and metadata."""

    __tablename__ = "caption_history"

    id = db.Column(db.Integer, primary_key=True)
    image_filename = db.Column(db.String(255), nullable=False)
    caption = db.Column(db.Text, nullable=False)
    hashtags = db.Column(db.Text, default="", nullable=False)
    category = db.Column(db.String(64), default="General", nullable=False)
    is_favorite = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    def to_dict(self) -> dict:
        """Serialize record to a dictionary."""
        return {
            "id": self.id,
            "image_filename": self.image_filename,
            "caption": self.caption,
            "hashtags": self.hashtags,
            "category": self.category,
            "is_favorite": self.is_favorite,
            "created_at": self.created_at.isoformat(),
        }
