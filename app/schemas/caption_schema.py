"""Validation helpers for caption API parameters."""

from typing import Mapping
from app.exceptions import ValidationError


def validate_caption_params(data: Mapping[str, str]) -> dict:
    """Validate and parse caption generation parameters."""
    try:
        num_captions = int(data.get("num_captions", 1))
        min_length = int(data.get("min_length", 5))
        max_length = int(data.get("max_length", 50))
        temperature = float(data.get("temperature", 1.0))
    except (TypeError, ValueError) as exc:
        raise ValidationError("Invalid numeric parameter in request.") from exc

    if not (1 <= num_captions <= 5):
        raise ValidationError("num_captions must be between 1 and 5.")
    if min_length < 1 or max_length < min_length:
        raise ValidationError("Invalid length bounds: require 1 <= min_length <= max_length.")
    if not (0.0 < temperature <= 2.0):
        raise ValidationError("temperature must be in (0.0, 2.0].")

    return {
        "num_captions": num_captions,
        "min_length": min_length,
        "max_length": max_length,
        "temperature": temperature,
    }
