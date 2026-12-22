"""Unit tests for caption and hashtag service."""

from unittest.mock import MagicMock, patch
from app.services.caption_service import (
    extract_hashtags,
    generate_batch_captions,
    generate_caption,
    generate_captions,
)


def test_extract_hashtags():
    assert extract_hashtags("a cute dog, running fast in park") == "#a #cute #dog #running #fast"
    assert extract_hashtags("") == ""


@patch("app.services.caption_service.get_caption_model")
def test_generate_caption_mocked(mock_get_model):
    mock_model = MagicMock(return_value=[{"generated_text": "a cat on a sofa"}])
    mock_get_model.return_value = mock_model

    result = generate_caption("dummy.jpg")
    assert result == "a cat on a sofa"
    mock_model.assert_called_once_with("dummy.jpg")


@patch("app.services.model_service.get_model_service")
def test_generate_captions_multiple(mock_get_service):
    mock_service = MagicMock()
    mock_service.predict.return_value = [
        {"generated_text": "a cat on a sofa"},
        {"generated_text": "a sleeping cat"},
    ]
    mock_get_service.return_value = mock_service

    captions = generate_captions("dummy.jpg", num_captions=2)
    assert captions == ["a cat on a sofa", "a sleeping cat"]
    mock_service.predict.assert_called_once()


def test_generate_captions_invalid_length():
    import pytest
    from app.exceptions import ValidationError

    with pytest.raises(ValidationError, match="Invalid caption length bounds"):
        generate_captions("dummy.jpg", min_length=20, max_length=10)


def test_generate_captions_invalid_creativity():
    import pytest
    from app.exceptions import ValidationError

    with pytest.raises(ValidationError, match="Temperature"):
        generate_captions("dummy.jpg", temperature=0.0)
    with pytest.raises(ValidationError, match="top_p"):
        generate_captions("dummy.jpg", top_p=1.5)


@patch("app.services.caption_service.generate_captions")
def test_generate_batch_captions(mock_gen):
    mock_gen.side_effect = [["a red car"], ["a blue sky"]]
    batch = generate_batch_captions(["img1.jpg", "img2.jpg"])
    assert len(batch) == 2
    assert batch[0]["caption"] == "a red car"
    assert batch[0]["hashtags"] == "#a #red #car"
    assert batch[1]["caption"] == "a blue sky"
