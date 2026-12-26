"""Integration tests for Batch Queue Dashboard UI."""


def test_batch_ui_renders(client):
    """GET /batch should return 200 and include batch.js."""
    resp = client.get("/batch")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Batch Queue Dashboard" in html
    assert "batch.js" in html
