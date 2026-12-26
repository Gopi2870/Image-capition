"""Unit tests for ContentGeneratorService."""

import pytest

from app.services.content_generator_service import ContentGeneratorService


def test_social_caption_formatting_and_limits():
    """Social captions should format hashtags/CTA and respect platform limits."""
    svc = ContentGeneratorService()
    ig = svc.generate_social_caption("Mountain sunrise", "instagram", ["nature", "#travel"], "Save this!")
    assert "#nature" in ig
    assert "#travel" in ig
    assert "Save this!" in ig

    tw = svc.generate_social_caption("A" * 300, "twitter", ["long"])
    assert len(tw) <= 280

    with pytest.raises(ValueError):
        svc.generate_social_caption("Hello", "tiktok", [])


def test_ecommerce_and_alt_text():
    """E-commerce descriptions and WCAG alt-text should be generated cleanly."""
    svc = ContentGeneratorService()
    ecom = svc.generate_ecommerce_description(
        "Trail Runner Pro",
        "Lightweight running shoe on a forest trail",
        ["Breathable mesh", "Vibram outsole"],
    )
    assert ecom.title == "Trail Runner Pro"
    assert len(ecom.bullet_points) == 2
    assert len(ecom.seo_keywords) > 0

    assert svc.generate_alt_text("A golden retriever", is_decorative=True) == ""
    assert svc.generate_alt_text("A golden retriever sitting on grass.") == "A golden retriever sitting on grass"
