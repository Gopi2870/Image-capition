"""Unit tests for OCRService."""

import json
import pytest

from app.services.ocr_service import OCRService


def test_ocr_extract_modes():
    """OCRService should support general, document, and screenshot modes."""
    service = OCRService()
    doc = service.extract_text("invoice.png", language="en", mode="document")
    assert "INVOICE #1042" in doc.full_text
    assert doc.word_count() > 0

    screen = service.extract_text("screen.png", language="es", mode="screenshot")
    assert "Two-Factor Authentication" in screen.full_text
    assert screen.language == "es"


def test_ocr_correction_and_export():
    """OCRService should apply corrections and export to txt, md, and json."""
    service = OCRService()
    res = service.extract_text("img.png")
    corrected = service.apply_correction(res, "Corrected text content")
    assert corrected.full_text == "Corrected text content"

    assert service.export_text(corrected, "txt") == "Corrected text content"
    assert "# Extracted Text" in service.export_text(corrected, "md")
    parsed = json.loads(service.export_text(corrected, "json"))
    assert parsed["full_text"] == "Corrected text content"


def test_ocr_invalid_language_or_format():
    """OCRService should reject unsupported languages and export formats."""
    service = OCRService()
    with pytest.raises(ValueError):
        service.extract_text("img.png", language="xx")
    res = service.extract_text("img.png")
    with pytest.raises(ValueError):
        service.export_text(res, "pdf")
