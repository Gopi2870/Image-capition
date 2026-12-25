"""Integration tests for REST API v2 endpoints."""

import io
from PIL import Image


def _make_png_bytes() -> io.BytesIO:
    buf = io.BytesIO()
    Image.new("RGB", (200, 200), color="teal").save(buf, format="PNG")
    buf.seek(0)
    return buf


def test_api_v2_providers_and_caption(client):
    """GET /api/v2/providers and POST /api/v2/captions/generate should succeed."""
    resp = client.get("/api/v2/providers")
    assert resp.status_code == 200
    assert len(resp.get_json()["providers"]) >= 1

    resp = client.post(
        "/api/v2/captions/generate",
        data={"image": (_make_png_bytes(), "test.png"), "mode": "creative", "length": "short"},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 200
    assert "caption" in resp.get_json()


def test_api_v2_vision_endpoints(client):
    """POST /api/v2/detect, /ocr, /classify, and /quality should return structured JSON."""
    for endpoint in ("/api/v2/detect", "/api/v2/ocr", "/api/v2/classify", "/api/v2/quality"):
        resp = client.post(
            endpoint,
            data={"image": (_make_png_bytes(), "test.png")},
            content_type="multipart/form-data",
        )
        assert resp.status_code == 200, f"{endpoint} failed: {resp.get_json()}"


def test_api_v2_translate_dataset_and_analytics(client):
    """Translate, dataset creation/stats, and analytics endpoints should work."""
    t_resp = client.post("/api/v2/translate", json={"text": "Hello world", "target_lang": "hi"})
    assert t_resp.status_code == 200
    assert "[Hindi]" in t_resp.get_json()["translated_text"]

    ds_resp = client.post("/api/v2/datasets", json={"name": "TestSet"})
    assert ds_resp.status_code == 201
    ds_id = ds_resp.get_json()["dataset_id"]

    stats_resp = client.get(f"/api/v2/datasets/{ds_id}/stats")
    assert stats_resp.status_code == 200
    assert stats_resp.get_json()["name"] == "TestSet"

    ana_resp = client.get("/api/v2/analytics")
    assert ana_resp.status_code == 200
    assert "total_events" in ana_resp.get_json()
