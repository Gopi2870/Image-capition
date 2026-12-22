"""Unit tests for hashtag intelligence service."""

from app.services.hashtag_service import (
    deduplicate_hashtags,
    extract_keywords,
    generate_contextual_hashtags,
    score_hashtags,
)


def test_extract_keywords_filters_stopwords_and_short_words():
    keywords = extract_keywords("A cute dog is running on the green grass!")
    assert keywords == ["cute", "dog", "running", "green", "grass"]
    assert "the" not in keywords
    assert "is" not in keywords


def test_generate_contextual_hashtags():
    tags = generate_contextual_hashtags(["dog", "beach"])
    assert "dog" in tags
    assert "dogsofinstagram" in tags
    assert "ocean" in tags


def test_score_hashtags_ranks_source_keywords_higher():
    scored = score_hashtags(["dog", "pet", "dog", "ocean"], ["dog"])
    assert scored[0][0] == "dog"
    assert scored[0][1] > scored[1][1]


def test_deduplicate_hashtags():
    result = deduplicate_hashtags(["#Dog", "dog", "Cat", "#cat", ""])
    assert result == ["Dog", "Cat"]
