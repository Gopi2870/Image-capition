"""Service for managing caption history records."""

from app.extensions import db
from app.models.caption import CaptionHistory


def save_caption_history(
    image_filename: str,
    caption: str,
    hashtags: str = "",
    category: str = "General",
) -> CaptionHistory:
    """Persist a new caption history entry."""
    entry = CaptionHistory(
        image_filename=image_filename,
        caption=caption,
        hashtags=hashtags,
        category=category,
    )
    db.session.add(entry)
    db.session.commit()
    return entry


def get_recent_history(limit: int = 20) -> list[CaptionHistory]:
    """Return the most recent caption history entries."""
    return (
        CaptionHistory.query.order_by(CaptionHistory.created_at.desc())
        .limit(limit)
        .all()
    )


def search_history(query: str, limit: int = 20) -> list[CaptionHistory]:
    """Search caption history by caption text or hashtags."""
    pattern = f"%{query.strip()}%"
    return (
        CaptionHistory.query.filter(
            db.or_(
                CaptionHistory.caption.ilike(pattern),
                CaptionHistory.hashtags.ilike(pattern),
            )
        )
        .order_by(CaptionHistory.created_at.desc())
        .limit(limit)
        .all()
    )
