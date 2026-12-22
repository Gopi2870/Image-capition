"""Unit tests for image intelligence service."""

from app.services.image_service import detect_objects


def test_detect_objects():
    objs = detect_objects("A dog and a person sitting by a tree near a car")
    assert objs == ["dog", "person", "tree", "car"]
