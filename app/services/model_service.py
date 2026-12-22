"""BLIP model lifecycle and inference service."""

import logging
from typing import Any, Optional
import torch
from transformers import pipeline
from app.exceptions import ModelInferenceError

logger = logging.getLogger(__name__)


def detect_device() -> int:
    """Return 0 for CUDA GPU if available, otherwise -1 for CPU."""
    return 0 if torch.cuda.is_available() else -1


class BLIPModelService:
    """Manages loading and running the BLIP image-to-text pipeline."""

    def __init__(
        self,
        model_name: str = "Salesforce/blip-image-captioning-base",
        device: Optional[int] = None,
    ) -> None:
        self.model_name = model_name
        self.device = detect_device() if device is None else device
        self._pipeline: Optional[Any] = None

    @property
    def is_loaded(self) -> bool:
        """Return True if the model pipeline is currently loaded."""
        return self._pipeline is not None

    def load(self) -> Any:
        """Lazily load and return the Hugging Face pipeline."""
        if self._pipeline is None:
            try:
                logger.info("Loading BLIP model: %s on device %s", self.model_name, self.device)
                self._pipeline = pipeline(
                    "image-to-text", model=self.model_name, device=self.device
                )
            except Exception as exc:
                logger.exception("Failed to load BLIP model: %s", self.model_name)
                raise ModelInferenceError(f"Failed to load model '{self.model_name}': {exc}") from exc
        return self._pipeline

    def predict(self, image_input: Any, **kwargs: Any) -> list[dict[str, Any]]:
        """Run inference on an image path or PIL Image."""
        model = self.load()
        try:
            with torch.inference_mode():
                return model(image_input, **kwargs)
        except Exception as exc:
            logger.exception("BLIP inference failed")
            raise ModelInferenceError(f"Caption inference failed: {exc}") from exc


_MODEL_CACHE: dict[str, BLIPModelService] = {}


def get_model_service(
    model_name: str = "Salesforce/blip-image-captioning-base",
) -> BLIPModelService:
    """Return a cached BLIPModelService instance for the given model name."""
    if model_name not in _MODEL_CACHE:
        _MODEL_CACHE[model_name] = BLIPModelService(model_name=model_name)
    return _MODEL_CACHE[model_name]


def clear_model_cache() -> None:
    """Clear all cached model service instances."""
    _MODEL_CACHE.clear()
