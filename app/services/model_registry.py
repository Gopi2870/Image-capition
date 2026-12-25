"""Model lifecycle management and multi-provider adapter registry."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class CaptionResult:
    """Structured result from a captioning provider."""

    text: str
    confidence: float
    provider: str
    mode: str = "standard"
    length: str = "medium"
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseVisionProvider(ABC):
    """Abstract base class for AI vision model adapters."""

    name: str = "base"
    supports_confidence: bool = False

    def __init__(self) -> None:
        self._loaded: bool = False
        self._loaded_at: Optional[datetime] = None

    @property
    def is_loaded(self) -> bool:
        """Return whether the model is currently loaded in memory."""
        return self._loaded

    def ensure_loaded(self) -> None:
        """Lazy-load the model if not already loaded."""
        if not self._loaded:
            self.load()
            self._loaded = True
            self._loaded_at = datetime.now(timezone.utc)

    @abstractmethod
    def load(self) -> None:
        """Load model weights or initialize client."""

    def unload(self) -> None:
        """Release model resources."""
        self._loaded = False
        self._loaded_at = None

    @abstractmethod
    def generate_caption(
        self,
        image_path: str,
        length: str = "medium",
        mode: str = "standard",
        **kwargs: Any,
    ) -> CaptionResult:
        """Generate a caption for the given image."""


class MockVisionProvider(BaseVisionProvider):
    """Deterministic lightweight vision provider for testing and CPU fallback."""

    name = "mock-vision"
    supports_confidence = True

    def load(self) -> None:
        """No-op load for lightweight mock provider."""

    def generate_caption(
        self,
        image_path: str,
        length: str = "medium",
        mode: str = "standard",
        **kwargs: Any,
    ) -> CaptionResult:
        self.ensure_loaded()
        base = f"A {mode} view of the uploaded image"
        if length == "short":
            text = f"{base}."
        elif length == "detailed":
            text = (
                f"{base}, showcasing clear composition, balanced lighting, "
                "and distinct visual subjects."
            )
        else:
            text = f"{base} with clear subjects and natural lighting."
        return CaptionResult(
            text=text,
            confidence=0.92,
            provider=self.name,
            mode=mode,
            length=length,
            metadata={"image_path": image_path},
        )


class BlipVisionProvider(BaseVisionProvider):
    """Adapter wrapping the existing BLIP model service."""

    name = "blip-base"
    supports_confidence = False

    def __init__(self) -> None:
        super().__init__()
        self._service: Any = None

    def load(self) -> None:
        from app.services.model_service import ModelService

        self._service = ModelService()

    def generate_caption(
        self,
        image_path: str,
        length: str = "medium",
        mode: str = "standard",
        **kwargs: Any,
    ) -> CaptionResult:
        self.ensure_loaded()
        max_tokens = {"short": 20, "medium": 45, "detailed": 80}.get(length, 45)
        raw_caption = self._service.generate_caption(image_path, max_new_tokens=max_tokens)
        return CaptionResult(
            text=raw_caption,
            confidence=0.85,
            provider=self.name,
            mode=mode,
            length=length,
        )


class ModelRegistry:
    """Central registry for managing AI model providers and their lifecycles."""

    def __init__(self) -> None:
        self._providers: Dict[str, BaseVisionProvider] = {}
        self._default_provider: Optional[str] = None

    def register(self, provider: BaseVisionProvider, default: bool = False) -> None:
        """Register a vision provider."""
        self._providers[provider.name] = provider
        if default or self._default_provider is None:
            self._default_provider = provider.name

    def get(self, name: Optional[str] = None) -> BaseVisionProvider:
        """Retrieve a provider by name or return the default provider."""
        target = name or self._default_provider
        if not target or target not in self._providers:
            raise KeyError(f"Vision provider '{target}' is not registered.")
        return self._providers[target]

    def list_providers(self) -> List[Dict[str, Any]]:
        """Return metadata for all registered providers."""
        return [
            {
                "name": p.name,
                "loaded": p.is_loaded,
                "supports_confidence": p.supports_confidence,
                "is_default": p.name == self._default_provider,
            }
            for p in self._providers.values()
        ]

    def unload_all(self) -> None:
        """Unload all currently loaded providers."""
        for provider in self._providers.values():
            if provider.is_loaded:
                provider.unload()
