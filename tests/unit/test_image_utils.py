"""Unit tests for image upload validation."""

import io
import pytest
from PIL import Image
from werkzeug.datastructures import FileStorage
from app.exceptions import ValidationError
from app.utils.image_utils import is_allowed_extension, preprocess_image, validate_image_file


def test_is_allowed_extension():
    allowed = {"png", "jpg", "jpeg"}
    assert is_allowed_extension("photo.png", allowed) is True
    assert is_allowed_extension("photo.JPG", allowed) is True
    assert is_allowed_extension("script.exe", allowed) is False
    assert is_allowed_extension("noext", allowed) is False


def test_validate_image_file_valid(sample_image_bytes):
    fs = FileStorage(stream=sample_image_bytes, filename="test.png")
    validate_image_file(fs, {"png", "jpg"})


def test_validate_image_file_missing():
    with pytest.raises(ValidationError, match="No image file provided"):
        validate_image_file(None, {"png"})


def test_validate_image_file_bad_extension(sample_image_bytes):
    fs = FileStorage(stream=sample_image_bytes, filename="test.txt")
    with pytest.raises(ValidationError, match="Unsupported file format"):
        validate_image_file(fs, {"png", "jpg"})


def test_validate_image_file_corrupt_content():
    fs = FileStorage(stream=io.BytesIO(b"not-an-image"), filename="fake.png")
    with pytest.raises(ValidationError, match="not a valid image"):
        validate_image_file(fs, {"png"})


def test_validate_image_file_exceeds_dimensions():
    buf = io.BytesIO()
    Image.new("RGB", (200, 200)).save(buf, format="PNG")
    buf.seek(0)
    fs = FileStorage(stream=buf, filename="large.png")
    with pytest.raises(ValidationError, match="exceed maximum allowed"):
        validate_image_file(fs, {"png"}, max_width=100, max_height=100)


def test_preprocess_image_converts_rgba_and_resizes(tmp_path):
    img_path = tmp_path / "rgba.png"
    Image.new("RGBA", (2000, 1000), color=(255, 0, 0, 128)).save(img_path)

    processed = preprocess_image(str(img_path), max_size=(500, 500))
    assert processed.mode == "RGB"
    assert processed.size == (500, 250)
