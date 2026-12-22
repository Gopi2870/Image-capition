"""Performance and caching overhead tests for the AI caption engine."""

import time
from unittest.mock import MagicMock, patch
from PIL import Image
from app.services.model_service import clear_model_cache, get_model_service
from app.utils.image_utils import preprocess_image


@patch("app.services.model_service.pipeline")
def test_cached_model_loads_only_once_across_many_predictions(mock_pipeline):
    clear_model_cache()
    mock_pipe = MagicMock(return_value=[{"generated_text": "fast caption"}])
    mock_pipeline.return_value = mock_pipe

    start = time.perf_counter()
    for _ in range(50):
        service = get_model_service("Salesforce/blip-image-captioning-base")
        service.predict("dummy.jpg")
    elapsed = time.perf_counter() - start

    assert mock_pipeline.call_count == 1
    assert mock_pipe.call_count == 50
    assert elapsed < 1.0


def test_preprocess_image_performance(tmp_path):
    img_path = tmp_path / "large.png"
    Image.new("RGB", (2000, 2000), color=(50, 100, 150)).save(img_path)

    start = time.perf_counter()
    processed = preprocess_image(str(img_path), max_size=(1024, 1024))
    elapsed = time.perf_counter() - start

    assert processed.size == (1024, 1024)
    assert elapsed < 2.0
