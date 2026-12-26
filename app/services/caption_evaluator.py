"""Caption evaluation and quality scoring service."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class CaptionEvaluation:
    """Structured quality evaluation of an image caption."""

    score: float
    word_count: int
    unique_word_ratio: float
    has_punctuation: bool
    suggestions: List[str] = field(default_factory=list)


class CaptionEvaluator:
    """Scores image captions on clarity, lexical diversity, and length."""

    def evaluate(self, caption: str) -> CaptionEvaluation:
        """Evaluate a caption and return a 0-100 quality score with suggestions."""
        cleaned = caption.strip()
        if not cleaned:
            return CaptionEvaluation(
                score=0.0,
                word_count=0,
                unique_word_ratio=0.0,
                has_punctuation=False,
                suggestions=["Caption is empty; provide a descriptive sentence."],
            )

        words = [w.strip(".,!?;:\"'").lower() for w in cleaned.split() if w.strip()]
        word_count = len(words)
        unique_ratio = round(len(set(words)) / word_count, 3) if word_count else 0.0
        has_punct = cleaned[-1] in ".!?"

        suggestions: List[str] = []
        score = 50.0

        if 6 <= word_count <= 25:
            score += 25.0
        elif word_count < 6:
            score += 10.0
            suggestions.append("Add more descriptive detail (aim for 6-25 words).")
        else:
            score += 15.0
            suggestions.append("Consider tightening the caption for conciseness.")

        if unique_ratio >= 0.75:
            score += 15.0
        else:
            score += 5.0
            suggestions.append("Reduce repeated words to improve readability.")

        if has_punct:
            score += 10.0
        else:
            suggestions.append("End the caption with proper punctuation.")

        return CaptionEvaluation(
            score=min(100.0, round(score, 2)),
            word_count=word_count,
            unique_word_ratio=unique_ratio,
            has_punctuation=has_punct,
            suggestions=suggestions,
        )
