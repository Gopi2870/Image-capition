"""Unit tests for caption and hashtag service."""

from unittest.mock import MagicMock, patch
from app.services.caption_service import extract_hashtags, generate_caption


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
