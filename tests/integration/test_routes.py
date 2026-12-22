"""Integration tests for main routes."""

from unittest.mock import patch


def test_home_get(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"AI Image Caption Studio" in response.data


def test_home_post_missing_image(client):
    response = client.post("/", data={}, content_type="multipart/form-data")
    assert response.status_code == 400
    assert response.get_json()["error"] == "No image file provided."


@patch("app.routes.main.generate_caption", return_value="a sunny beach with waves")
def test_home_post_valid_image(mock_gen, client, sample_image_bytes):
    response = client.post(
        "/",
        data={"image": (sample_image_bytes, "beach.png")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 200
    assert b"a sunny beach with waves" in response.data
    assert b"#a" in response.data
    mock_gen.assert_called_once()
