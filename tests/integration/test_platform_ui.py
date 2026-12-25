"""Integration tests for the /platform responsive UI route."""


def test_platform_ui_renders(client):
    """GET /platform should return 200 and include core platform sections."""
    resp = client.get("/platform")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "AI Image Intelligence" in html
    assert "Caption Generator" in html
    assert "Object Detection" in html
    assert "platform.js" in html
