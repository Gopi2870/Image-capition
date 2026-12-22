"""Social media and content platform caption formatting service."""

from app.services.hashtag_service import format_instagram_hashtags


def format_instagram_caption(caption: str, tags: list[str] | None = None) -> str:
    """Format a caption and hashtags for Instagram (max 2,200 chars)."""
    clean = caption.strip().capitalize()
    if not clean.endswith((".", "!", "?")):
        clean += "."
    hashtag_block = " ".join(format_instagram_hashtags(tags or []))
    combined = f"{clean}\n\n{hashtag_block}" if hashtag_block else clean
    return combined[:2200]
