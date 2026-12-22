"""Unit tests for BLIPModelService."""

from unittest.mock import MagicMock, patch
import pytest
from app.exceptions import ModelInferenceError
from app.services.model_service import BLIPModelService


@patch("app.services.model_service.pipeline")
def test_blip_model_service_lazy_load_and_predict(mock_pipeline):
    mock_pipe = MagicMock(return_value=[{"generated_text": "a dog in grass"}])
    mock_pipeline.return_value = mock_pipe

    service = BLIPModelService("Salesforce/blip-image-captioning-base")
    assert service.is_loaded is False

    result = service.predict("test.jpg")
    assert service.is_loaded is True
    assert result == [{"generated_text": "a dog in grass"}]
    mock_pipeline.assert_called_once_with("image-to-text", model="Salesforce/blip-image-captioning-base")


@patch("app.services.model_service.pipeline", side_effect=RuntimeError("weights missing"))
def test_blip_model_service_load_error(_mock_pipeline):
    service = BLIPModelService("invalid/model")
    with pytest.raises(ModelInferenceError, match="Failed to load model"):
        service.load()
