"""Hashtag intelligence service: keyword extraction, scoring, and formatting."""

from collections import Counter
import json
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


def score_hashtags(
    candidates: list[str], source_keywords: list[str]
) -> list[tuple[str, float]]:
    """Score and rank hashtag candidates by relevance."""
    counts = Counter(tag.lower() for tag in candidates)
    source_set = {kw.lower() for kw in source_keywords}
    scored: list[tuple[str, float]] = []
    for tag, freq in counts.items():
        score = float(freq)
        if tag in source_set:
            score += 2.0
        if 4 <= len(tag) <= 15:
            score += 1.0
        scored.append((tag, score))
    scored.sort(key=lambda item: (-item[1], item[0]))
    return scored


def deduplicate_hashtags(tags: list[str]) -> list[str]:
    """Remove duplicate hashtags case-insensitively while preserving order."""
    seen: set[str] = set()
    unique: list[str] = []
    for tag in tags:
        clean = tag.lstrip("#").strip()
        key = clean.lower()
        if clean and key not in seen:
            seen.add(key)
            unique.append(clean)
    return unique


def format_instagram_hashtags(tags: list[str], limit: int = 30) -> list[str]:
    """Format hashtags for Instagram (lowercase, up to 30 tags)."""
    unique = deduplicate_hashtags(tags)
    capped = unique[: min(limit, 30)]
    return [f"#{tag.lower()}" for tag in capped]


def merge_custom_hashtags(
    generated_tags: list[str], custom_tags: list[str]
) -> list[str]:
    """Sanitize and merge user-provided custom hashtags with generated tags."""
    sanitized_custom = [
        re.sub(r"[^a-zA-Z0-9_]", "", tag.lstrip("#").strip())
        for tag in custom_tags
    ]
    combined = [t for t in sanitized_custom if t] + list(generated_tags)
    return deduplicate_hashtags(combined)


CATEGORY_KEYWORDS: dict[str, set[str]] = {
    "Nature": {"tree", "forest", "mountain", "sunset", "sky", "ocean", "beach", "flower", "grass"},
    "Food": {"food", "coffee", "cake", "pizza", "meal", "restaurant", "plate", "drink"},
    "Travel": {"travel", "city", "street", "building", "bridge", "hotel", "airport", "vacation"},
    "Technology": {"laptop", "computer", "phone", "screen", "keyboard", "code", "desk"},
    "Animals": {"dog", "cat", "bird", "horse", "animal", "pet", "puppy", "kitten"},
    "People": {"person", "man", "woman", "child", "people", "smiling", "portrait"},
}


def classify_caption_category(caption: str) -> str:
    """Classify a caption into a high-level content category."""
    words = set(extract_keywords(caption, min_length=2))
    best_category = "General"
    best_hits = 0
    for category, kw_set in CATEGORY_KEYWORDS.items():
        hits = len(words & kw_set)
        if hits > best_hits:
            best_hits = hits
            best_category = category
    return best_category


def export_hashtags(tags: list[str], fmt: str = "txt") -> str:
    """Export hashtags in txt, json, or csv format."""
    from app.exceptions import ValidationError

    normalized = [f"#{t.lstrip('#').strip()}" for t in tags if t.lstrip("#").strip()]
    fmt_lower = fmt.lower()
    if fmt_lower == "txt":
        return " ".join(normalized)
    if fmt_lower == "json":
        return json.dumps({"hashtags": normalized})
    if fmt_lower == "csv":
        return ",".join(normalized)
    raise ValidationError(f"Unsupported export format: {fmt}")


def format_linkedin_hashtags(tags: list[str], limit: int = 5) -> list[str]:
    """Format hashtags for LinkedIn (PascalCase, up to 5 professional tags)."""
    unique = deduplicate_hashtags(tags)
    capped = unique[: min(limit, 5)]
    return [f"#{tag[0].upper() + tag[1:]}" if len(tag) > 1 else f"#{tag.upper()}" for tag in capped]


def format_facebook_hashtags(tags: list[str], limit: int = 5) -> list[str]:
    """Format hashtags for Facebook (up to 5 conversational tags)."""
    unique = deduplicate_hashtags(tags)
    capped = unique[: min(limit, 5)]
    return [f"#{tag.lower()}" for tag in capped]


def merge_custom_hashtags(
    generated_tags: list[str], custom_tags: list[str]
) -> list[str]:
    """Sanitize and merge user-provided custom hashtags with generated tags."""
    sanitized_custom = [
        re.sub(r"[^a-zA-Z0-9_]", "", tag.lstrip("#").strip())
        for tag in custom_tags
    ]
    combined = [t for t in sanitized_custom if t] + list(generated_tags)
    return deduplicate_hashtags(combined)


CATEGORY_KEYWORDS: dict[str, set[str]] = {
    "Nature": {"tree", "forest", "mountain", "sunset", "sky", "ocean", "beach", "flower", "grass"},
    "Food": {"food", "coffee", "cake", "pizza", "meal", "restaurant", "plate", "drink"},
    "Travel": {"travel", "city", "street", "building", "bridge", "hotel", "airport", "vacation"},
    "Technology": {"laptop", "computer", "phone", "screen", "keyboard", "code", "desk"},
    "Animals": {"dog", "cat", "bird", "horse", "animal", "pet", "puppy", "kitten"},
    "People": {"person", "man", "woman", "child", "people", "smiling", "portrait"},
}


def classify_caption_category(caption: str) -> str:
    """Classify a caption into a high-level content category."""
    words = set(extract_keywords(caption, min_length=2))
    best_category = "General"
    best_hits = 0
    for category, kw_set in CATEGORY_KEYWORDS.items():
        hits = len(words & kw_set)
        if hits > best_hits:
            best_hits = hits
            best_category = category
    return best_category


def export_hashtags(tags: list[str], fmt: str = "txt") -> str:
    """Export hashtags in txt, json, or csv format."""
    from app.exceptions import ValidationError

    normalized = [f"#{t.lstrip('#').strip()}" for t in tags if t.lstrip("#").strip()]
    fmt_lower = fmt.lower()
    if fmt_lower == "txt":
        return " ".join(normalized)
    if fmt_lower == "json":
        return json.dumps({"hashtags": normalized})
    if fmt_lower == "csv":
        return ",".join(normalized)
    raise ValidationError(f"Unsupported export format: {fmt}")
