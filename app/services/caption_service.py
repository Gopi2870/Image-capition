"""Service for generating image captions and hashtags."""

import logging
from typing import Any, Optional
from transformers import pipeline

logger = logging.getLogger(__name__)
_caption_model: Optional[Any] = None


def get_caption_model(model_name: str = "Salesforce/blip-image-captioning-base") -> Any:
    """Lazily initialize and return the Hugging Face image-to-text pipeline."""
    global _caption_model
    if _caption_model is None:
        logger.info("Loading BLIP model: %s", model_name)
        _caption_model = pipeline("image-to-text", model=model_name)
    return _caption_model


def generate_caption(image_path: str) -> str:
    """Generate a caption for the given image file path."""
    model = get_caption_model()
    result = model(image_path)
    return result[0]["generated_text"]


def extract_hashtags(caption: str, limit: int = 5) -> str:
    """Extract hashtag strings from a caption."""
    return " ".join(
        "#" + word.replace(",", "").strip()
        for word in caption.split()[:limit]
        if word.replace(",", "").strip()
    )
