"""Object detection service with bounding box filtering, counting, and annotation."""

from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Protocol

from PIL import Image, ImageDraw


@dataclass
class BoundingBox:
    """Normalized or pixel bounding box coordinates."""

    x1: float
    y1: float
    x2: float
    y2: float

    def area(self) -> float:
        """Compute bounding box area."""
        return max(0.0, self.x2 - self.x1) * max(0.0, self.y2 - self.y1)


@dataclass
class DetectedObject:
    """Single detected object with label, confidence, and bounding box."""

    label: str
    confidence: float
    bbox: BoundingBox


@dataclass
class ObjectDetectionResult:
    """Aggregated object detection output."""

    objects: List[DetectedObject] = field(default_factory=list)
    provider: str = "mock-detector"

    def count_by_label(self) -> Dict[str, int]:
        """Return object counts grouped by category label."""
        return dict(Counter(obj.label for obj in self.objects))

    def filter_by_confidence(self, min_confidence: float) -> List[DetectedObject]:
        """Return objects meeting the minimum confidence threshold."""
        return [obj for obj in self.objects if obj.confidence >= min_confidence]

    def filter_by_categories(self, categories: List[str]) -> List[DetectedObject]:
        """Return objects matching any of the given category labels."""
        allowed = {c.lower() for c in categories}
        return [obj for obj in self.objects if obj.label.lower() in allowed]


class ObjectDetectorAdapter(Protocol):
    """Protocol for object detection model adapters."""

    def detect(self, image_path: str) -> List[DetectedObject]:
        """Run object detection on an image file."""


class MockObjectDetector:
    """Deterministic object detector for automated tests and CPU fallback."""

    def detect(self, image_path: str) -> List[DetectedObject]:
        return [
            DetectedObject("person", 0.95, BoundingBox(10, 20, 110, 220)),
            DetectedObject("dog", 0.88, BoundingBox(120, 140, 200, 230)),
            DetectedObject("person", 0.72, BoundingBox(220, 30, 300, 210)),
        ]


class ObjectDetectionService:
    """Service for object detection, filtering, comparison, and image annotation."""

    def __init__(self, detector: Optional[ObjectDetectorAdapter] = None) -> None:
        self.detector = detector or MockObjectDetector()

    def detect_objects(
        self,
        image_path: str,
        min_confidence: float = 0.5,
        categories: Optional[List[str]] = None,
    ) -> ObjectDetectionResult:
        """Detect objects and apply optional confidence and category filters."""
        raw = self.detector.detect(image_path)
        result = ObjectDetectionResult(objects=raw)
        filtered = result.filter_by_confidence(min_confidence)
        if categories:
            allowed = {c.lower() for c in categories}
            filtered = [obj for obj in filtered if obj.label.lower() in allowed]
        return ObjectDetectionResult(objects=filtered, provider=result.provider)

    def annotate_image(
        self,
        image_path: str,
        output_path: str,
        min_confidence: float = 0.5,
    ) -> ObjectDetectionResult:
        """Draw bounding boxes and labels onto the image and save to output_path."""
        detection = self.detect_objects(image_path, min_confidence=min_confidence)
        with Image.open(image_path).convert("RGB") as img:
            draw = ImageDraw.Draw(img)
            for obj in detection.objects:
                coords = [obj.bbox.x1, obj.bbox.y1, obj.bbox.x2, obj.bbox.y2]
                draw.rectangle(coords, outline="lime", width=2)
                draw.text((obj.bbox.x1 + 4, obj.bbox.y1 + 4), f"{obj.label} {obj.confidence:.2f}", fill="lime")
            img.save(output_path)
        return detection

    @staticmethod
    def compare_detections(
        first: ObjectDetectionResult, second: ObjectDetectionResult
    ) -> Dict[str, Any]:
        """Compare object counts between two detection results."""
        c1 = first.count_by_label()
        c2 = second.count_by_label()
        all_labels = sorted(set(c1.keys()) | set(c2.keys()))
        return {
            label: {"first": c1.get(label, 0), "second": c2.get(label, 0)}
            for label in all_labels
        }
