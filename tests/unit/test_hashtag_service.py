"""Unit tests for hashtag intelligence service."""

from app.services.hashtag_service import extract_keywords


def test_extract_keywords_filters_stopwords_and_short_words():
    keywords = extract_keywords("A cute dog is running on the green grass!")
    assert keywords == ["cute", "dog", "running", "green", "grass"]
    assert "the" not in keywords
    assert "is" not in keywords
