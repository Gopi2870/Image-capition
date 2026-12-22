"""Unit tests for hashtag intelligence service."""

from app.services.hashtag_service import (
    classify_caption_category,
    deduplicate_hashtags,
    export_hashtags,
    extract_keywords,
    format_facebook_hashtags,
    format_instagram_hashtags,
    format_linkedin_hashtags,
    generate_contextual_hashtags,
    merge_custom_hashtags,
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


def test_format_instagram_hashtags_caps_at_30():
    tags = [f"tag{i}" for i in range(40)]
    formatted = format_instagram_hashtags(tags)
    assert len(formatted) == 30
    assert formatted[0] == "#tag0"


def test_format_linkedin_hashtags_pascal_case_and_capped():
    tags = ["tech", "ai", "coding", "python", "cloud", "extra"]
    formatted = format_linkedin_hashtags(tags)
    assert len(formatted) == 5
    assert formatted[0] == "#Tech"


def test_format_facebook_hashtags_capped():
    tags = ["fun", "weekend", "friends", "party", "music", "extra"]
    formatted = format_facebook_hashtags(tags)
    assert len(formatted) == 5
    assert formatted[0] == "#fun"


def test_merge_custom_hashtags():
    merged = merge_custom_hashtags(["nature", "sky"], ["#MyBrand!", "sky"])
    assert merged == ["MyBrand", "sky", "nature"]


def test_classify_caption_category():
    assert classify_caption_category("a cute dog and puppy playing") == "Animals"
    assert classify_caption_category("a laptop on a wooden desk") == "Technology"
    assert classify_caption_category("abstract geometric shapes") == "General"


def test_export_hashtags():
    import json
    import pytest
    from app.exceptions import ValidationError

    assert export_hashtags(["dog", "#cat"], "txt") == "#dog #cat"
    assert json.loads(export_hashtags(["dog"], "json")) == {"hashtags": ["#dog"]}
    assert export_hashtags(["dog", "cat"], "csv") == "#dog,#cat"
    with pytest.raises(ValidationError, match="Unsupported export format"):
        export_hashtags(["dog"], "xml")
