"""Unit tests for CaptionEvaluator."""

from app.services.caption_evaluator import CaptionEvaluator


def test_caption_evaluator_scoring():
    """CaptionEvaluator should score well-formed captions higher than empty/short ones."""
    ev = CaptionEvaluator()
    empty = ev.evaluate("")
    assert empty.score == 0.0

    good = ev.evaluate("A golden retriever running across a sunlit green meadow.")
    assert good.score >= 90.0
    assert good.has_punctuation is True
    assert good.word_count == 9
