"""Unit tests for ClassificationService and ImageSimilarityIndex."""

import pytest

from app.services.classification_service import ClassificationService


def test_classification_and_custom_categories():
    """ClassificationService should return top-k predictions and support custom labels."""
    service = ClassificationService()
    res = service.classify_image("beach.jpg", top_k=2)
    assert len(res.predictions) == 2
    assert res.predictions[0].confidence >= res.predictions[1].confidence

    service.add_custom_category("architecture")
    service.add_custom_category("minimalism")
    custom_res = service.classify_image("building.jpg", top_k=2, use_custom=True)
    assert [p.label for p in custom_res.predictions] == ["architecture", "minimalism"]


def test_similarity_search():
    """ImageSimilarityIndex should rank identical/close vectors highest."""
    service = ClassificationService()
    service.similarity_index.add("img1", [1.0, 0.0, 0.0])
    service.similarity_index.add("img2", [0.8, 0.6, 0.0])
    service.similarity_index.add("img3", [0.0, 1.0, 0.0])

    matches = service.similarity_index.search([1.0, 0.0, 0.0], top_k=2)
    assert matches[0][0] == "img1"
    assert matches[0][1] == pytest.approx(1.0)
    assert matches[1][0] == "img2"
