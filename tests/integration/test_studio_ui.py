"""Integration tests for the /studio Visual Image Annotation Studio."""


def test_studio_ui_renders(client):
    """GET /studio should return 200 and include canvas and studio.js."""
    resp = client.get("/studio")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Visual Image Annotation Studio" in html
    assert "annotation-canvas" in html
    assert "studio.js" in html
