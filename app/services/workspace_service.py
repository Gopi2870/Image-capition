"""User workspace services: library, statistics, and caption comparison."""

from app.models.caption import CaptionHistory


def get_caption_library(page: int = 1, per_page: int = 20) -> dict:
    """Return paginated caption library entries."""
    pagination = CaptionHistory.query.order_by(
        CaptionHistory.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    return {
        "items": [item.to_dict() for item in pagination.items],
        "total": pagination.total,
        "page": pagination.page,
        "pages": pagination.pages,
    }


def get_usage_statistics() -> dict:
    """Compute overall captioning usage statistics."""
    from collections import Counter

    entries = CaptionHistory.query.all()
    categories = Counter(e.category for e in entries)
    favorites = sum(1 for e in entries if e.is_favorite)
    return {
        "total_captions": len(entries),
        "favorite_count": favorites,
        "category_breakdown": dict(categories),
    }
