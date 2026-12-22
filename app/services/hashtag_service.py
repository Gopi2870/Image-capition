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
