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


def generate_captions(
    image_path: str,
    num_captions: int = 1,
    min_length: int = 5,
    max_length: int = 50,
    temperature: float = 1.0,
    top_p: float = 0.9,
    do_sample: bool = False,
    model_name: str = "Salesforce/blip-image-captioning-base",
    **generate_kwargs: Any,
) -> list[str]:
    """Generate one or more captions for the given image file path."""
    from app.exceptions import ValidationError
    from app.services.model_service import get_model_service

    if min_length < 1 or max_length < min_length:
        raise ValidationError("Invalid caption length bounds: require 1 <= min_length <= max_length.")
    if not (0.0 < temperature <= 2.0):
        raise ValidationError("Temperature must be in (0.0, 2.0].")
    if not (0.0 < top_p <= 1.0):
        raise ValidationError("top_p must be in (0.0, 1.0].")

    service = get_model_service(model_name)
    kwargs = dict(generate_kwargs)
    kwargs["min_length"] = min_length
    kwargs["max_length"] = max_length
    if do_sample or num_captions > 1:
        kwargs["do_sample"] = True
        kwargs["temperature"] = temperature
        kwargs["top_p"] = top_p
    if num_captions > 1:
        kwargs.setdefault("num_return_sequences", num_captions)

    results = service.predict(image_path, generate_kwargs=kwargs) if kwargs else service.predict(image_path)
    return [item["generated_text"].strip() for item in results]


def generate_caption(image_path: str) -> str:
    """Generate a single caption for the given image file path."""
    model = get_caption_model()
    result = model(image_path)
    return result[0]["generated_text"]


def generate_batch_captions(
    image_paths: list[str],
    hashtag_limit: int = 5,
    **kwargs: Any,
) -> list[dict[str, str]]:
    """Generate captions and hashtags for a batch of image paths."""
    results: list[dict[str, str]] = []
    for path in image_paths:
        captions = generate_captions(path, **kwargs)
        caption = captions[0] if captions else ""
        results.append(
            {
                "image_path": path,
                "caption": caption,
                "hashtags": extract_hashtags(caption, limit=hashtag_limit),
            }
        )
    return results


def extract_hashtags(caption: str, limit: int = 5) -> str:
    """Extract hashtag strings from a caption."""
    return " ".join(
        "#" + word.replace(",", "").strip()
        for word in caption.split()[:limit]
        if word.replace(",", "").strip()
    )
