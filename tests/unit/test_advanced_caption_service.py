"""Unit tests for ModelRegistry and AdvancedCaptionService."""

import pytest

from app.services.advanced_caption_service import AdvancedCaptionService
from app.services.model_registry import MockVisionProvider, ModelRegistry


def _build_service() -> AdvancedCaptionService:
    registry = ModelRegistry()
    registry.register(MockVisionProvider(), default=True)
    return AdvancedCaptionService(registry)


def test_model_registry_lifecycle():
    """Registry should lazy-load providers and support unloading."""
    registry = ModelRegistry()
    provider = MockVisionProvider()
    registry.register(provider, default=True)
    assert not provider.is_loaded

    provider.generate_caption("dummy.jpg")
    assert provider.is_loaded

    registry.unload_all()
    assert not provider.is_loaded


def test_generate_variants():
    """AdvancedCaptionService should produce short, medium, and detailed variants."""
    service = _build_service()
    variants = service.generate_variants("dummy.jpg", mode="creative")
    assert set(variants.keys()) == {"short", "medium", "detailed"}
    assert len(variants["short"].text) < len(variants["detailed"].text)
    assert variants["medium"].confidence > 0.0


def test_mode_formatting_and_validation():
    """Service should apply mode formatting and reject invalid modes."""
    service = _build_service()
    alt = service.generate("dummy.jpg", mode="accessibility_alt")
    assert alt.text.startswith("Image of ")

    ecom = service.generate(
        "dummy.jpg", mode="ecommerce", preferences={"brand": "Acme"}
    )
    assert ecom.text.startswith("Acme: ")

    with pytest.raises(ValueError):
        service.generate("dummy.jpg", mode="invalid_mode")
