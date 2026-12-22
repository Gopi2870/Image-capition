"""Unit tests for image intelligence service."""

from PIL import Image
from app.services.image_service import classify_image_type, detect_objects


def test_detect_objects():
    objs = detect_objects("A dog and a person sitting by a tree near a car")
    assert objs == ["dog", "person", "tree", "car"]


def test_classify_image_type(tmp_path):
    p1 = tmp_path / "photo.jpg"
    Image.new("RGB", (32, 32)).save(p1)
    assert classify_image_type(str(p1)) == "photograph"

    p2 = tmp_path / "logo.png"
    Image.new("RGBA", (32, 32)).save(p2)
    assert classify_image_type(str(p2)) == "graphic_with_alpha"
