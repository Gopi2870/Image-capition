"""Image intelligence service: dimensions, colors, quality, scene, and alt text."""

import re
from PIL import Image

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


def classify_image_type(image_path: str) -> str:
    """Classify image type based on format and color mode."""
    with Image.open(image_path) as img:
        if img.format == "GIF":
            return "animated"
        if img.mode in {"RGBA", "LA", "P"}:
            return "graphic_with_alpha"
        return "photograph"
