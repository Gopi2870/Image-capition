"""Unit tests for social media caption formatting service."""

from app.services.social_service import (
    format_facebook_caption,
    format_instagram_caption,
    format_linkedin_caption,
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
