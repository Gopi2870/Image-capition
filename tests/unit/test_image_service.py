"""Unit tests for image intelligence service."""

from PIL import Image
from app.services.image_service import (
    assess_image_quality,
    classify_image_type,
    classify_scene,
    detect_objects,
    extract_dominant_colors,
    generate_alt_text,
    get_image_dimensions,
)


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


def test_classify_scene():
    assert classify_scene("a sunset over the ocean") == "outdoor_nature"
    assert classify_scene("a laptop on an office desk") == "indoor"
    assert classify_scene("abstract pattern") == "general"


def test_extract_dominant_colors(tmp_path):
    p = tmp_path / "red.png"
    Image.new("RGB", (64, 64), color=(255, 0, 0)).save(p)
    colors = extract_dominant_colors(str(p), num_colors=1)
    assert colors == ["#ff0000"]


def test_get_image_dimensions(tmp_path):
    p = tmp_path / "wide.png"
    Image.new("RGB", (200, 100)).save(p)
    dims = get_image_dimensions(str(p))
    assert dims == {"width": 200, "height": 100, "aspect_ratio": 2.0, "orientation": "landscape"}


def test_assess_image_quality(tmp_path):
    p = tmp_path / "small.png"
    Image.new("RGB", (64, 64), color=(128, 128, 128)).save(p)
    quality = assess_image_quality(str(p))
    assert quality["resolution_tier"] == "low"
    assert 120 <= quality["avg_brightness"] <= 135


def test_generate_alt_text():
    assert generate_alt_text("a photo of a dog in a park") == "A dog in a park"
    assert len(generate_alt_text("x " * 100)) <= 125


def test_analyze_image_endpoint(client, sample_image_bytes):
    response = client.post(
        "/images/analyze",
        data={"image": (sample_image_bytes, "test.png"), "caption": "a dog on a beach"},
        content_type="multipart/form-data",
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["dimensions"]["width"] == 64
    assert data["scene"] == "outdoor_nature"
    assert "dog" in data["objects"]
