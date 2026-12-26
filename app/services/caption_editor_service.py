"""AI Caption Editor service with templates, version history, and formatting."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List


@dataclass
class CaptionVersion:
    """Single version snapshot of an edited caption."""

    version: int
    text: str
    edited_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class CaptionEditorService:
    """Provides caption editing, templates, version history, and platform formatting."""

    DEFAULT_TEMPLATES: Dict[str, str] = {
        "instagram": "{caption}\n\n{hashtags}",
        "linkedin": "{caption}\n\nKey takeaway: {cta}\n{hashtags}",
        "twitter": "{caption} {hashtags}",
        "youtube": "About this image:\n{caption}\n\nTags: {hashtags}",
        "ecommerce": "Product Highlight: {caption}",
    }

    def __init__(self) -> None:
        self.saved_templates: Dict[str, str] = dict(self.DEFAULT_TEMPLATES)
        self._versions: Dict[str, List[CaptionVersion]] = {}

    def edit_caption(self, caption_id: str, new_text: str) -> CaptionVersion:
        """Save a new version of an edited caption."""
        history = self._versions.setdefault(caption_id, [])
        version = CaptionVersion(version=len(history) + 1, text=new_text.strip())
        history.append(version)
        return version

    def get_history(self, caption_id: str) -> List[CaptionVersion]:
        """Return version history for a caption."""
        return list(self._versions.get(caption_id, []))

    def save_template(self, name: str, pattern: str) -> None:
        """Save or update a custom caption template."""
        self.saved_templates[name.strip().lower()] = pattern

    def apply_template(
        self,
        template_name: str,
        caption: str,
        hashtags: str = "",
        cta: str = "Learn more.",
    ) -> str:
        """Format a caption using a named template."""
        key = template_name.strip().lower()
        if key not in self.saved_templates:
            raise KeyError(f"Template '{template_name}' not found.")
        return self.saved_templates[key].format(
            caption=caption.strip(),
            hashtags=hashtags.strip(),
            cta=cta.strip(),
        ).strip()

    @staticmethod
    def get_metrics(text: str) -> Dict[str, int]:
        """Return character and word counts for a caption."""
        stripped = text.strip()
        words = len(stripped.split()) if stripped else 0
        return {"characters": len(stripped), "words": words}
