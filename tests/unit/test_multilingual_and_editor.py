"""Unit tests for MultilingualService and CaptionEditorService."""

import pytest

from app.services.caption_editor_service import CaptionEditorService
from app.services.multilingual_service import MultilingualService


def test_multilingual_translation_and_history():
    """MultilingualService should translate into supported languages and record history."""
    service = MultilingualService()
    res = service.translate_caption("A sunny beach", target_lang="te")
    assert "[Telugu]" in res.translated_text
    assert len(service.history) == 1

    with pytest.raises(ValueError):
        service.translate_caption("Hello", target_lang="xx")


def test_caption_editor_versions_templates_and_metrics():
    """CaptionEditorService should track versions, apply templates, and count metrics."""
    editor = CaptionEditorService()
    v1 = editor.edit_caption("cap-1", "First draft")
    v2 = editor.edit_caption("cap-1", "Second polished draft")
    assert v1.version == 1
    assert v2.version == 2
    assert len(editor.get_history("cap-1")) == 2

    formatted = editor.apply_template("instagram", "Sunset view", "#sunset #nature")
    assert "Sunset view" in formatted
    assert "#sunset" in formatted

    metrics = editor.get_metrics("Second polished draft")
    assert metrics == {"characters": 21, "words": 3}
