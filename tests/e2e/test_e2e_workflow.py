"""End-to-end workflow tests across UI, API, image intelligence, and health."""

import io
from unittest.mock import patch
from PIL import Image
from app.extensions import db


@patch("app.routes.api.generate_captions", return_value=["a golden retriever on a beach"])
def test_full_e2e_platform_workflow(_mock_gen, app, client):
    with app.app_context():
        db.create_all()

    assert client.get("/health").status_code == 200
    assert client.get("/metrics").status_code == 200

    buf = io.BytesIO()
    Image.new("RGB", (120, 80), color=(20, 120, 220)).save(buf, format="PNG")
    raw_bytes = buf.getvalue()

    api_resp = client.post(
        "/api/v1/caption",
        data={"image": (io.BytesIO(raw_bytes), "beach.png")},
        content_type="multipart/form-data",
    )
    assert api_resp.status_code == 200
    payload = api_resp.get_json()
    assert payload["captions"] == ["a golden retriever on a beach"]
    assert payload["category"] == "Nature"

    analyze_resp = client.post(
        "/images/analyze",
        data={"image": (io.BytesIO(raw_bytes), "beach.png"), "caption": payload["captions"][0]},
        content_type="multipart/form-data",
    )
    assert analyze_resp.status_code == 200
    assert analyze_resp.get_json()["dimensions"]["orientation"] == "landscape"
