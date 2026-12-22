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


def filter_history(
    category: str | None = None,
    favorites_only: bool = False,
    limit: int = 20,
) -> list[CaptionHistory]:
    """Filter caption history by category and/or favorite status."""
    q = CaptionHistory.query
    if category:
        q = q.filter(CaptionHistory.category == category)
    if favorites_only:
        q = q.filter(CaptionHistory.is_favorite.is_(True))
    return q.order_by(CaptionHistory.created_at.desc()).limit(limit).all()


def toggle_favorite(entry_id: int) -> CaptionHistory:
    """Toggle the favorite status of a caption history entry."""
    from app.exceptions import ValidationError

    entry = db.session.get(CaptionHistory, entry_id)
    if entry is None:
        raise ValidationError(f"Caption history entry {entry_id} not found.")
    entry.is_favorite = not entry.is_favorite
    db.session.commit()
    return entry


def cleanup_old_history(days: int = 30) -> int:
    """Delete non-favorite caption history entries older than `days`."""
    from datetime import datetime, timedelta, timezone

    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    deleted = CaptionHistory.query.filter(
        CaptionHistory.is_favorite.is_(False),
        CaptionHistory.created_at < cutoff,
    ).delete()
    db.session.commit()
    return deleted
