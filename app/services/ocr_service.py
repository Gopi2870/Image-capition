"""OCR text extraction service with multilingual, document, and export support."""

import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Protocol


@dataclass
class OCRBlock:
    """Represents a recognized text block."""

    text: str
    confidence: float
    language: str = "en"


@dataclass
class OCRResult:
    """Structured OCR extraction result."""

    full_text: str
    blocks: List[OCRBlock] = field(default_factory=list)
    mode: str = "general"
    language: str = "en"

    def word_count(self) -> int:
        """Return total extracted word count."""
        return len(self.full_text.split()) if self.full_text.strip() else 0


class OCRAdapter(Protocol):
    """Protocol for OCR engine adapters."""

    def extract(self, image_path: str, language: str = "en", mode: str = "general") -> List[OCRBlock]:
        """Extract text blocks from an image."""


class MockOCRAdapter:
    """Deterministic OCR adapter for testing and CPU fallback."""

    def extract(self, image_path: str, language: str = "en", mode: str = "general") -> List[OCRBlock]:
        if mode == "document":
            return [
                OCRBlock("INVOICE #1042", 0.98, language),
                OCRBlock("Total Due: $249.00", 0.95, language),
            ]
        if mode == "screenshot":
            return [
                OCRBlock("Settings > Account > Security", 0.96, language),
                OCRBlock("Two-Factor Authentication: Enabled", 0.94, language),
            ]
        return [OCRBlock("Sample extracted text from image.", 0.93, language)]


class OCRService:
    """Service for extracting, correcting, and exporting text from images."""

    SUPPORTED_LANGUAGES = {"en", "te", "hi", "ta", "es", "fr", "de"}

    def __init__(self, adapter: Optional[OCRAdapter] = None) -> None:
        self.adapter = adapter or MockOCRAdapter()

    def extract_text(
        self,
        image_path: str,
        language: str = "en",
        mode: str = "general",
    ) -> OCRResult:
        """Extract text from an image in general, document, or screenshot mode."""
        if language not in self.SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported OCR language: {language}")
        blocks = self.adapter.extract(image_path, language=language, mode=mode)
        full_text = "\n".join(b.text for b in blocks)
        return OCRResult(full_text=full_text, blocks=blocks, mode=mode, language=language)

    @staticmethod
    def apply_correction(result: OCRResult, corrected_text: str) -> OCRResult:
        """Return a new OCRResult with user-corrected text."""
        return OCRResult(
            full_text=corrected_text.strip(),
            blocks=result.blocks,
            mode=result.mode,
            language=result.language,
        )

    @staticmethod
    def export_text(result: OCRResult, fmt: str = "txt") -> str:
        """Export OCR result as txt, md, or json."""
        fmt_lower = fmt.lower()
        if fmt_lower == "txt":
            return result.full_text
        if fmt_lower == "md":
            return f"# Extracted Text ({result.language}, {result.mode})\n\n{result.full_text}\n"
        if fmt_lower == "json":
            payload: Dict[str, object] = {
                "language": result.language,
                "mode": result.mode,
                "word_count": result.word_count(),
                "full_text": result.full_text,
                "blocks": [
                    {"text": b.text, "confidence": b.confidence, "language": b.language}
                    for b in result.blocks
                ],
            }
            return json.dumps(payload, indent=2)
        raise ValueError(f"Unsupported export format: {fmt}")
