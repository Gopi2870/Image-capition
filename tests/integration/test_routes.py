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


def test_regenerate_without_upload(client):
    response = client.post("/regenerate")
    assert response.status_code == 400
    assert "No uploaded image found" in response.get_json()["error"]


@patch("app.routes.main.generate_captions", return_value=["a vibrant sunset over ocean"])
def test_regenerate_with_upload(mock_gens, client, sample_image_bytes, app):
    import os

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    img_path = os.path.join(app.config["UPLOAD_FOLDER"], "upload.jpg")
    with open(img_path, "wb") as f:
        f.write(sample_image_bytes.read())

    response = client.post("/regenerate")
    assert response.status_code == 200
    data = response.get_json()
    assert data["caption"] == "a vibrant sunset over ocean"
    assert "#a" in data["hashtags"]
