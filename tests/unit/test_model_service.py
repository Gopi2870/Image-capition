"""Unit tests for BLIPModelService."""

from unittest.mock import MagicMock, patch
import pytest
from app.exceptions import ModelInferenceError
from app.services.model_service import (
    BLIPModelService,
    clear_model_cache,
    detect_device,
    get_model_service,
)


@patch("app.services.model_service.pipeline")
def test_blip_model_service_lazy_load_and_predict(mock_pipeline):
    mock_pipe = MagicMock(return_value=[{"generated_text": "a dog in grass"}])
    mock_pipeline.return_value = mock_pipe

    service = BLIPModelService("Salesforce/blip-image-captioning-base")
    assert service.is_loaded is False

    result = service.predict("test.jpg")
    assert service.is_loaded is True
    assert result == [{"generated_text": "a dog in grass"}]
    mock_pipeline.assert_called_once_with(
        "image-to-text", model="Salesforce/blip-image-captioning-base", device=service.device
    )


@patch("app.services.model_service.pipeline", side_effect=RuntimeError("weights missing"))
def test_blip_model_service_load_error(_mock_pipeline):
    service = BLIPModelService("invalid/model")
    with pytest.raises(ModelInferenceError, match="Failed to load model"):
        service.load()


def test_model_cache_reuses_instance():
    clear_model_cache()
    s1 = get_model_service("Salesforce/blip-image-captioning-base")
    s2 = get_model_service("Salesforce/blip-image-captioning-base")
    assert s1 is s2
    clear_model_cache()
    s3 = get_model_service("Salesforce/blip-image-captioning-base")
    assert s3 is not s1


@patch("app.services.model_service.torch.cuda.is_available", return_value=True)
def test_detect_device_gpu(_mock_cuda):
    assert detect_device() == 0


@patch("app.services.model_service.torch.cuda.is_available", return_value=False)
def test_detect_device_cpu(_mock_cuda):
    assert detect_device() == -1
