"""Image intelligence service: dimensions, colors, quality, scene, and alt text."""

import re

COMMON_OBJECTS = {
    "dog", "cat", "car", "tree", "person", "man", "woman", "child", "bike",
    "laptop", "phone", "table", "chair", "cup", "book", "flower", "bird",
    "boat", "building", "mountain", "beach", "sky", "food", "pizza", "cake",
}


def detect_objects(caption: str) -> list[str]:
    """Extract recognized object nouns from an image caption."""
    tokens = re.findall(r"[a-zA-Z]+", caption.lower())
    seen: set[str] = set()
    found: list[str] = []
    for tok in tokens:
        if tok in COMMON_OBJECTS and tok not in seen:
            seen.add(tok)
            found.append(tok)
    return found
