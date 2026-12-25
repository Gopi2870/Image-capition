"""Image classification and similarity search service."""

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Protocol, Tuple


@dataclass
class CategoryPrediction:
    """Single category prediction with confidence score."""

    label: str
    confidence: float


@dataclass
class ClassificationResult:
    """Multi-label image classification result."""

    predictions: List[CategoryPrediction] = field(default_factory=list)

    def top_k(self, k: int = 3) -> List[CategoryPrediction]:
        """Return top-k predictions sorted by confidence descending."""
        return sorted(self.predictions, key=lambda p: p.confidence, reverse=True)[:k]


class ClassifierAdapter(Protocol):
    """Protocol for image classification adapters."""

    def classify(self, image_path: str, candidate_labels: Optional[List[str]] = None) -> List[CategoryPrediction]:
        """Predict categories for an image."""


class MockClassifierAdapter:
    """Deterministic classifier adapter for automated tests."""

    def classify(self, image_path: str, candidate_labels: Optional[List[str]] = None) -> List[CategoryPrediction]:
        defaults = [
            CategoryPrediction("nature", 0.91),
            CategoryPrediction("landscape", 0.84),
            CategoryPrediction("outdoor", 0.78),
            CategoryPrediction("travel", 0.65),
        ]
        if candidate_labels:
            return [
                CategoryPrediction(lbl, round(max(0.1, 0.9 - idx * 0.12), 2))
                for idx, lbl in enumerate(candidate_labels)
            ]
        return defaults


class ImageSimilarityIndex:
    """In-memory cosine similarity index for image embeddings."""

    def __init__(self) -> None:
        self._vectors: Dict[str, List[float]] = {}

    def add(self, image_id: str, embedding: List[float]) -> None:
        """Register an embedding vector for an image."""
        if not embedding:
            raise ValueError("Embedding vector cannot be empty.")
        self._vectors[image_id] = embedding

    def search(self, query_embedding: List[float], top_k: int = 5) -> List[Tuple[str, float]]:
        """Return top-k most similar image IDs with cosine similarity scores."""
        scored = [
            (img_id, self._cosine_similarity(query_embedding, vec))
            for img_id, vec in self._vectors.items()
        ]
        return sorted(scored, key=lambda item: item[1], reverse=True)[:top_k]

    @staticmethod
    def _cosine_similarity(a: List[float], b: List[float]) -> float:
        if len(a) != len(b):
            raise ValueError("Embedding dimensions must match.")
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(y * y for y in b))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return dot / (norm_a * norm_b)


class ClassificationService:
    """Service for multi-label classification, custom categories, and similarity search."""

    def __init__(self, adapter: Optional[ClassifierAdapter] = None) -> None:
        self.adapter = adapter or MockClassifierAdapter()
        self.custom_categories: List[str] = []
        self.similarity_index = ImageSimilarityIndex()

    def add_custom_category(self, label: str) -> None:
        """Register a custom category label."""
        cleaned = label.strip()
        if cleaned and cleaned not in self.custom_categories:
            self.custom_categories.append(cleaned)

    def classify_image(
        self,
        image_path: str,
        top_k: int = 3,
        use_custom: bool = False,
    ) -> ClassificationResult:
        """Classify an image and return top-k predictions."""
        candidates = self.custom_categories if (use_custom and self.custom_categories) else None
        preds = self.adapter.classify(image_path, candidate_labels=candidates)
        result = ClassificationResult(predictions=preds)
        return ClassificationResult(predictions=result.top_k(top_k))
