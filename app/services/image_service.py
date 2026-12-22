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


SCENE_KEYWORDS: dict[str, set[str]] = {
    "outdoor_nature": {"forest", "mountain", "beach", "ocean", "sky", "park", "grass", "sunset"},
    "urban": {"city", "street", "building", "road", "bridge", "car", "traffic"},
    "indoor": {"room", "desk", "kitchen", "sofa", "bed", "office", "table", "chair"},
}


def classify_scene(caption: str) -> str:
    """Classify the scene setting from a caption."""
    words = set(re.findall(r"[a-zA-Z]+", caption.lower()))
    for scene, kw_set in SCENE_KEYWORDS.items():
        if words & kw_set:
            return scene
    return "general"


def extract_dominant_colors(image_path: str, num_colors: int = 3) -> list[str]:
    """Extract dominant hex colors from an image."""
    with Image.open(image_path) as img:
        rgb = img.convert("RGB").resize((100, 100))
        quantized = rgb.quantize(colors=num_colors)
        palette = quantized.getpalette() or []
        counts = sorted(quantized.getcolors() or [], reverse=True)
        hex_colors: list[str] = []
        for _count, idx in counts[:num_colors]:
            r, g, b = palette[idx * 3 : idx * 3 + 3]
            hex_colors.append(f"#{r:02x}{g:02x}{b:02x}")
        return hex_colors


def get_image_dimensions(image_path: str) -> dict:
    """Return width, height, aspect ratio, and orientation of an image."""
    with Image.open(image_path) as img:
        w, h = img.size
        orientation = "landscape" if w > h else ("portrait" if h > w else "square")
        return {
            "width": w,
            "height": h,
            "aspect_ratio": round(w / h, 2) if h else 0.0,
            "orientation": orientation,
        }


def assess_image_quality(image_path: str) -> dict:
    """Assess image resolution tier and average brightness."""
    with Image.open(image_path) as img:
        w, h = img.size
        pixels = w * h
        tier = "high" if pixels >= 1_000_000 else ("medium" if pixels >= 250_000 else "low")
        gray = img.convert("L").resize((64, 64))
        hist = gray.getdata()
        avg_brightness = round(sum(hist) / len(hist), 2)
        return {"resolution_tier": tier, "avg_brightness": avg_brightness}


def extract_text_from_image(image_path: str) -> str:
    """Extract embedded text from an image using pytesseract if available."""
    try:
        import pytesseract

        with Image.open(image_path) as img:
            return pytesseract.image_to_string(img).strip()
    except ImportError:
        return ""


def generate_alt_text(caption: str, max_length: int = 125) -> str:
    """Generate concise WCAG-friendly alt text from a caption."""
    clean = re.sub(r"^(an? )?(image|photo|picture) of ", "", caption.strip(), flags=re.IGNORECASE)
    clean = clean.capitalize()
    if len(clean) <= max_length:
        return clean
    return clean[: max_length - 3].rstrip() + "..."


SUPPORTED_LANGUAGES = {"en", "es", "fr", "de", "hi", "ja"}


def localize_caption_metadata(caption: str, target_lang: str = "en") -> dict:
    """Return caption metadata tagged with a validated target language."""
    from app.exceptions import ValidationError

    lang = target_lang.lower().strip()
    if lang not in SUPPORTED_LANGUAGES:
        raise ValidationError(f"Unsupported language: {target_lang}")
    return {"language": lang, "caption": caption.strip()}
