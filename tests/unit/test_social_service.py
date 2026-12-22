"""Unit tests for social media caption formatting service."""

from app.services.social_service import (
    apply_caption_tone,
    enhance_with_emojis,
    format_facebook_caption,
    format_instagram_caption,
    format_linkedin_caption,
    format_product_description,
    format_seo_description,
    format_twitter_caption,
    format_youtube_description,
    validate_platform_caption,
)


def test_format_instagram_caption():
    result = format_instagram_caption("a sunset over the ocean", ["sunset", "ocean"])
    assert result.startswith("A sunset over the ocean.")
    assert "#sunset" in result
    assert len(result) <= 2200


def test_format_linkedin_caption():
    result = format_linkedin_caption("team collaborating at a desk", ["teamwork", "tech"])
    assert result.startswith("Team collaborating at a desk.")
    assert "#Teamwork" in result
    assert len(result) <= 3000


def test_format_facebook_caption():
    result = format_facebook_caption("weekend picnic in the park", ["weekend", "park"])
    assert result.startswith("Weekend picnic in the park.")
    assert "#weekend" in result


def test_format_twitter_caption_enforces_280_limit():
    long_text = "a " * 200
    result = format_twitter_caption(long_text, ["ai", "photo", "extra"])
    assert len(result) <= 280
    assert result.endswith("...")


def test_format_youtube_description():
    result = format_youtube_description("a drone shot of mountains", ["drone", "nature"])
    assert "A drone shot of mountains." in result
    assert "#drone" in result


def test_format_product_description():
    result = format_product_description("a sleek black watch", "ChronoX")
    assert result.startswith("ChronoX: A sleek black watch.")


def test_format_seo_description_respects_160_limit():
    long_cap = "word " * 50
    result = format_seo_description(long_cap, keyword="AI Vision")
    assert len(result) <= 160
    assert result.startswith("AI Vision - ")


def test_apply_caption_tone():
    import pytest
    from app.exceptions import ValidationError

    assert apply_caption_tone("a mountain view", "inspirational").startswith("Every frame")
    with pytest.raises(ValidationError, match="Unsupported caption tone"):
        apply_caption_tone("a mountain view", "unknown")


def test_enhance_with_emojis():
    result = enhance_with_emojis("a dog at the beach during sunset")
    assert "🐶" in result
    assert "🏖️" in result
    assert "🌅" in result


def test_validate_platform_caption():
    import pytest
    from app.exceptions import ValidationError

    assert validate_platform_caption("twitter", "Short tweet") is True
    with pytest.raises(ValidationError, match="exceeds twitter limit"):
        validate_platform_caption("twitter", "x" * 281)
    with pytest.raises(ValidationError, match="Unsupported platform"):
        validate_platform_caption("tiktok", "hello")
