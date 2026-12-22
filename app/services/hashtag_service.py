"""Hashtag intelligence service: keyword extraction, scoring, and formatting."""

import re

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "it", "its", "this", "that", "these", "those", "as", "into",
}


def extract_keywords(text: str, min_length: int = 3) -> list[str]:
    """Extract meaningful lowercase alphanumeric keywords from text."""
    tokens = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return [tok for tok in tokens if len(tok) >= min_length and tok not in STOPWORDS]


CONTEXT_MAP: dict[str, list[str]] = {
    "dog": ["dogsofinstagram", "pet", "animals"],
    "cat": ["catsofinstagram", "pet", "kitty"],
    "sunset": ["goldenhour", "sky", "nature"],
    "beach": ["ocean", "vacation", "travel"],
    "food": ["foodie", "delicious", "instafood"],
    "coffee": ["coffeetime", "cafe", "morning"],
    "car": ["automotive", "cars", "drive"],
    "mountain": ["hiking", "nature", "adventure"],
    "city": ["urban", "architecture", "streetphotography"],
    "laptop": ["tech", "workspace", "coding"],
}


def generate_contextual_hashtags(keywords: list[str]) -> list[str]:
    """Expand keywords into contextual hashtag candidates (without leading #)."""
    candidates: list[str] = list(keywords)
    for kw in keywords:
        candidates.extend(CONTEXT_MAP.get(kw, []))
    return candidates
