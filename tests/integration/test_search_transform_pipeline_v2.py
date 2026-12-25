"""Integration tests for NL search, image transform, and pipeline API v2 endpoints."""

import io
import pytest
from PIL import Image

from app.extensions import db
from app.repositories.caption_repository import CaptionRepository


@pytest.fixture(autouse=True)
def _setup_db(app):
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


def _png_bytes() -> io.BytesIO:
    buf = io.BytesIO()
    Image.new("RGB", (120, 120), color="coral").save(buf, format="PNG")
    buf.seek(0)
    return buf


def test_nl_search_v2(app, client):
    """POST /api/v2/search should rank matching captions by token overlap."""
    with app.app_context():
        repo = CaptionRepository()
        repo.create(image_filename="sunset.jpg", caption="Golden sunset over the ocean", category="Nature")
        repo.create(image_filename="desk.jpg", caption="Minimalist office desk setup", category="Work")

    resp = client.post("/api/v2/search", json={"query": "ocean sunset"})
    assert resp.status_code == 200
    results = resp.get_json()["results"]
    assert len(results) == 1
    assert results[0]["image_filename"] == "sunset.jpg"


def test_transform_and_pipeline_v2(client):
    """POST /api/v2/transform and /api/v2/pipelines/run should execute cleanly."""
    t_resp = client.post(
        "/api/v2/transform",
        data={"image": (_png_bytes(), "img.png"), "grayscale": "true", "brightness": "1.2"},
        content_type="multipart/form-data",
    )
    assert t_resp.status_code == 200
    assert t_resp.get_json()["image_data_uri"].startswith("data:image/png;base64,")

    p_resp = client.post(
        "/api/v2/pipelines/run",
        data={"image": (_png_bytes(), "img.png"), "steps": "quality,caption"},
        content_type="multipart/form-data",
    )
    assert p_resp.status_code == 200
    assert len(p_resp.get_json()["step_outputs"]) == 2
