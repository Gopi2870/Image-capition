"""Integration tests for Image Similarity Explorer UI."""


def test_similarity_ui_renders(client):
    """GET /similarity should return 200 and include similarity.js."""
    resp = client.get("/similarity")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Image Similarity Explorer" in html
    assert "similarity.js" in html
