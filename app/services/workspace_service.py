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


def compare_captions(caption_a: str, caption_b: str) -> dict:
    """Compare two captions by length and Jaccard word similarity."""
    words_a = set(caption_a.lower().split())
    words_b = set(caption_b.lower().split())
    union = words_a | words_b
    similarity = round(len(words_a & words_b) / len(union), 3) if union else 1.0
    return {
        "length_a": len(caption_a),
        "length_b": len(caption_b),
        "word_count_a": len(caption_a.split()),
        "word_count_b": len(caption_b.split()),
        "jaccard_similarity": similarity,
    }
