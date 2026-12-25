"""Multilingual caption translation service with provider adapters."""

from dataclasses import dataclass
from typing import Dict, List, Optional, Protocol


SUPPORTED_LANGUAGES: Dict[str, str] = {
    "en": "English",
    "te": "Telugu",
    "hi": "Hindi",
    "ta": "Tamil",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
}


@dataclass
class TranslationResult:
    """Result of translating a caption into a target language."""

    source_text: str
    translated_text: str
    source_lang: str
    target_lang: str
    provider: str


class TranslationAdapter(Protocol):
    """Protocol for translation provider adapters."""

    name: str

    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate text from source_lang to target_lang."""


class MockTranslationAdapter:
    """Deterministic translation adapter for automated tests and offline mode."""

    name = "mock-translator"

    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        if source_lang == target_lang:
            return text
        lang_name = SUPPORTED_LANGUAGES.get(target_lang, target_lang)
        return f"[{lang_name}] {text}"


class MultilingualService:
    """Manages language selection, translation, and multilingual caption history."""

    def __init__(self, adapter: Optional[TranslationAdapter] = None) -> None:
        self.adapter = adapter or MockTranslationAdapter()
        self.history: List[TranslationResult] = []

    def translate_caption(
        self,
        text: str,
        target_lang: str,
        source_lang: str = "en",
    ) -> TranslationResult:
        """Translate a caption into one of the supported languages."""
        if target_lang not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported target language: {target_lang}")
        if source_lang not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported source language: {source_lang}")

        translated = self.adapter.translate(text, source_lang, target_lang)
        result = TranslationResult(
            source_text=text,
            translated_text=translated,
            source_lang=source_lang,
            target_lang=target_lang,
            provider=self.adapter.name,
        )
        self.history.append(result)
        return result

    def list_languages(self) -> Dict[str, str]:
        """Return supported language codes and display names."""
        return dict(SUPPORTED_LANGUAGES)
