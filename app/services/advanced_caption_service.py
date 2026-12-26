"""Advanced AI caption generation service with multi-mode and comparison support."""

from typing import Any, Dict, List, Optional

from app.services.model_registry import CaptionResult, ModelRegistry


CAPTION_MODES = {
    "standard": "Clear, neutral description of the image.",
    "creative": "Expressive, storytelling-style caption.",
    "professional": "Formal, polished description for business use.",
    "social_media": "Engaging, shareable caption for social platforms.",
    "ecommerce": "Conversion-focused product description.",
    "accessibility_alt": "Concise, screen-reader-friendly alt text.",
}


class AdvancedCaptionService:
    """Orchestrates multi-length, multi-mode, and multi-provider captioning."""

    def __init__(self, registry: ModelRegistry) -> None:
        self.registry = registry

    def generate(
        self,
        image_path: str,
        length: str = "medium",
        mode: str = "standard",
        provider_name: Optional[str] = None,
        preferences: Optional[Dict[str, Any]] = None,
    ) -> CaptionResult:
        """Generate a single styled caption."""
        if mode not in CAPTION_MODES:
            raise ValueError(f"Unsupported caption mode: {mode}")
        provider = self.registry.get(provider_name)
        result = provider.generate_caption(image_path, length=length, mode=mode)
        result.text = self._apply_mode_formatting(result.text, mode, preferences or {})
        return result

    def generate_variants(
        self,
        image_path: str,
        mode: str = "standard",
        provider_name: Optional[str] = None,
    ) -> Dict[str, CaptionResult]:
        """Generate short, medium, and detailed variants for comparison."""
        return {
            length: self.generate(
                image_path, length=length, mode=mode, provider_name=provider_name
            )
            for length in ("short", "medium", "detailed")
        }

    def compare_providers(
        self,
        image_path: str,
        provider_names: Optional[List[str]] = None,
        length: str = "medium",
        mode: str = "standard",
    ) -> List[CaptionResult]:
        """Generate captions across multiple providers for side-by-side comparison."""
        targets = provider_names or [p["name"] for p in self.registry.list_providers()]
        return [
            self.generate(image_path, length=length, mode=mode, provider_name=name)
            for name in targets
        ]

    @staticmethod
    def _apply_mode_formatting(
        text: str, mode: str, preferences: Dict[str, Any]
    ) -> str:
        """Apply post-processing formatting based on mode and user preferences."""
        cleaned = text.strip()
        if mode == "accessibility_alt" and not cleaned.lower().startswith("image of"):
            cleaned = f"Image of {cleaned[0].lower()}{cleaned[1:]}" if cleaned else cleaned
        elif mode == "social_media" and preferences.get("include_cta"):
            cleaned = f"{cleaned} What do you think?"
        elif mode == "ecommerce" and preferences.get("brand"):
            cleaned = f"{preferences['brand']}: {cleaned}"
        return cleaned
