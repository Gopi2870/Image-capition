"""Social media and content platform caption formatting service."""

from app.services.hashtag_service import (
    format_facebook_hashtags,
    format_instagram_hashtags,
    format_linkedin_hashtags,
)


def format_instagram_caption(caption: str, tags: list[str] | None = None) -> str:
    """Format a caption and hashtags for Instagram (max 2,200 chars)."""
    clean = caption.strip().capitalize()
    if not clean.endswith((".", "!", "?")):
        clean += "."
    hashtag_block = " ".join(format_instagram_hashtags(tags or []))
    combined = f"{clean}\n\n{hashtag_block}" if hashtag_block else clean
    return combined[:2200]


def format_linkedin_caption(caption: str, tags: list[str] | None = None) -> str:
    """Format a caption and hashtags for LinkedIn (max 3,000 chars)."""
    clean = caption.strip().capitalize()
    if not clean.endswith((".", "!", "?")):
        clean += "."
    hashtag_block = " ".join(format_linkedin_hashtags(tags or []))
    combined = f"{clean}\n\n{hashtag_block}" if hashtag_block else clean
    return combined[:3000]


def format_facebook_caption(caption: str, tags: list[str] | None = None) -> str:
    """Format a caption and hashtags for Facebook."""
    clean = caption.strip().capitalize()
    if not clean.endswith((".", "!", "?")):
        clean += "."
    hashtag_block = " ".join(format_facebook_hashtags(tags or []))
    return f"{clean}\n\n{hashtag_block}" if hashtag_block else clean


def format_twitter_caption(caption: str, tags: list[str] | None = None) -> str:
    """Format a caption and up to 2 hashtags for X/Twitter (max 280 chars)."""
    clean = caption.strip().capitalize()
    short_tags = [f"#{t.lstrip('#').lower()}" for t in (tags or [])[:2] if t.lstrip("#")]
    hashtag_block = " ".join(short_tags)
    combined = f"{clean} {hashtag_block}".strip() if hashtag_block else clean
    if len(combined) <= 280:
        return combined
    return combined[:277].rstrip() + "..."


def format_youtube_description(caption: str, tags: list[str] | None = None) -> str:
    """Format a YouTube video/short description (max 5,000 chars)."""
    clean = caption.strip().capitalize()
    if not clean.endswith((".", "!", "?")):
        clean += "."
    tag_line = " ".join(f"#{t.lstrip('#').lower()}" for t in (tags or [])[:15] if t.lstrip("#"))
    parts = [clean, "Like and subscribe for more visual stories!"]
    if tag_line:
        parts.append(tag_line)
    return "\n\n".join(parts)[:5000]


def format_product_description(caption: str, product_name: str | None = None) -> str:
    """Format an e-commerce product description from an image caption."""
    clean = caption.strip().capitalize()
    if not clean.endswith((".", "!", "?")):
        clean += "."
    title = f"{product_name.strip()}: " if product_name and product_name.strip() else ""
    return f"{title}{clean} Designed for everyday quality and visual appeal."


def format_seo_description(caption: str, keyword: str | None = None) -> str:
    """Format an SEO meta description (max 160 chars)."""
    clean = caption.strip().capitalize()
    if keyword and keyword.strip() and keyword.lower() not in clean.lower():
        clean = f"{keyword.strip()} - {clean}"
    if len(clean) <= 160:
        return clean
    return clean[:157].rstrip() + "..."


TONE_PREFIXES: dict[str, str] = {
    "neutral": "",
    "casual": "Just capturing this moment: ",
    "professional": "A closer look at ",
    "witty": "Plot twist: ",
    "inspirational": "Every frame tells a story — ",
}


def apply_caption_tone(caption: str, tone: str = "neutral") -> str:
    """Apply a stylistic tone to a caption."""
    from app.exceptions import ValidationError

    key = tone.lower().strip()
    if key not in TONE_PREFIXES:
        raise ValidationError(f"Unsupported caption tone: {tone}")
    prefix = TONE_PREFIXES[key]
    clean = caption.strip()
    return f"{prefix}{clean}" if prefix else clean


EMOJI_MAP: dict[str, str] = {
    "dog": "🐶",
    "cat": "🐱",
    "sunset": "🌅",
    "ocean": "🌊",
    "beach": "🏖️",
    "coffee": "☕",
    "food": "🍽️",
    "mountain": "🏔️",
    "car": "🚗",
    "city": "🌆",
}


def enhance_with_emojis(caption: str, max_emojis: int = 3) -> str:
    """Append relevant emojis to a caption based on detected keywords."""
    words = [w.strip(".,!?").lower() for w in caption.split()]
    emojis: list[str] = []
    for word in words:
        emoji = EMOJI_MAP.get(word)
        if emoji and emoji not in emojis:
            emojis.append(emoji)
        if len(emojis) >= max_emojis:
            break
    return f"{caption.strip()} {' '.join(emojis)}".strip() if emojis else caption.strip()


PLATFORM_LIMITS: dict[str, int] = {
    "instagram": 2200,
    "linkedin": 3000,
    "facebook": 63206,
    "twitter": 280,
    "youtube": 5000,
    "seo": 160,
}


def validate_platform_caption(platform: str, text: str) -> bool:
    """Validate that caption text is non-empty and within platform character limits."""
    from app.exceptions import ValidationError

    key = platform.lower().strip()
    if key not in PLATFORM_LIMITS:
        raise ValidationError(f"Unsupported platform: {platform}")
    if not text or not text.strip():
        raise ValidationError("Caption text cannot be empty.")
    limit = PLATFORM_LIMITS[key]
    if len(text) > limit:
        raise ValidationError(f"Caption exceeds {key} limit of {limit} characters.")
    return True
