"""Unit tests for ObjectDetectionService."""

from PIL import Image

from app.services.object_detection_service import ObjectDetectionService


def test_detect_objects_filtering_and_counting():
    """ObjectDetectionService should filter by confidence and category and count labels."""
    service = ObjectDetectionService()
    res = service.detect_objects("dummy.jpg", min_confidence=0.8)
    assert len(res.objects) == 2
    assert res.count_by_label() == {"person": 1, "dog": 1}

    only_dogs = service.detect_objects("dummy.jpg", min_confidence=0.5, categories=["dog"])
    assert len(only_dogs.objects) == 1
    assert only_dogs.objects[0].label == "dog"


def test_annotate_image_creates_output(tmp_path):
    """annotate_image should draw bounding boxes and save an annotated image."""
    src = tmp_path / "src.png"
    dst = tmp_path / "annotated.png"
    Image.new("RGB", (320, 240), color="navy").save(src)

    service = ObjectDetectionService()
    result = service.annotate_image(str(src), str(dst), min_confidence=0.5)
    assert dst.exists()
    assert len(result.objects) == 3


def test_compare_detections():
    """compare_detections should diff object counts between two runs."""
    service = ObjectDetectionService()
    r1 = service.detect_objects("a.jpg", min_confidence=0.5)
    r2 = service.detect_objects("b.jpg", min_confidence=0.9)
    diff = service.compare_detections(r1, r2)
    assert diff["person"] == {"first": 2, "second": 1}
    assert diff["dog"] == {"first": 1, "second": 0}
