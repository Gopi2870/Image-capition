"""Integration and unit tests for REST API, validation, jobs, and rate limiting."""

from unittest.mock import patch
import pytest
from app.exceptions import ValidationError
from app.extensions import db
from app.schemas.caption_schema import validate_caption_params
from app.services.job_service import get_job_status, submit_job
from app.utils.rate_limiter import SlidingWindowRateLimiter


@patch("app.routes.api.generate_captions", return_value=["a mountain lake"])
def test_api_caption_and_history(mock_gen, app, client, sample_image_bytes):
    with app.app_context():
        db.create_all()

    resp = client.post(
        "/api/v1/caption",
        data={"image": (sample_image_bytes, "lake.png")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["captions"] == ["a mountain lake"]
    assert data["category"] == "Nature"

    hist = client.get("/api/v1/history")
    assert hist.status_code == 200
    assert hist.get_json()["count"] == 0


def test_validate_caption_params():
    parsed = validate_caption_params({"num_captions": "2", "min_length": "5", "max_length": "30"})
    assert parsed["num_captions"] == 2
    with pytest.raises(ValidationError):
        validate_caption_params({"num_captions": "10"})


def test_job_service_and_rate_limiter():
    job_id = submit_job(lambda x: x + 1, 41)
    import time
    time.sleep(0.05)
    status = get_job_status(job_id)
    assert status["status"] == "completed"
    assert status["result"] == 42

    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=60)
    assert limiter.is_allowed("ip1") is True
    assert limiter.is_allowed("ip1") is True
    assert limiter.is_allowed("ip1") is False
