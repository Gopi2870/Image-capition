"""Integration tests for frontend assets and accessibility attributes."""


def test_frontend_assets_linked(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"css/style.css" in response.data
    assert b"js/uploader.js" in response.data
    assert b'role="main"' in response.data
    assert b"aria-label=" in response.data
