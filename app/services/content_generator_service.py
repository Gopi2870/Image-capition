"""Content generator for social media, e-commerce, and accessibility alt-text."""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class EcommerceDescription:
    """Structured e-commerce product description."""

    title: str
    summary: str
    bullet_points: List[str] = field(default_factory=list)
    seo_keywords: List[str] = field(default_factory=list)


class ContentGeneratorService:
    """Generates platform-tailored social captions, product copy, and WCAG alt-text."""

    PLATFORM_LIMITS: Dict[str, int] = {
        "twitter": 280,
        "instagram": 2200,
        "linkedin": 3000,
        "youtube": 5000,
    }

    def generate_social_caption(
        self,
        base_caption: str,
        platform: str,
        hashtags: List[str],
        cta: str = "",
    ) -> str:
        """Format a caption for a specific social media platform within character limits."""
        key = platform.strip().lower()
        if key not in self.PLATFORM_LIMITS:
            raise ValueError(f"Unsupported social platform: {platform}")
        limit = self.PLATFORM_LIMITS[key]
        tag_str = " ".join(
            f"#{t.lstrip('#').strip()}" for t in hashtags if t.strip()
        )
        parts = [base_caption.strip()]
        if cta.strip():
            parts.append(cta.strip())
        if tag_str:
            parts.append(tag_str)
        combined = "\n\n".join(parts) if key in ("instagram", "linkedin") else " ".join(parts)
        return combined[:limit]

    def generate_ecommerce_description(
        self,
        product_name: str,
        base_caption: str,
        features: List[str],
    ) -> EcommerceDescription:
        """Generate a structured e-commerce product listing from an image caption."""
        keywords = [w.strip(".,!?").lower() for w in base_caption.split() if len(w) > 4][:6]
        return EcommerceDescription(
            title=product_name.strip(),
            summary=f"{product_name.strip()} — {base_caption.strip()}",
            bullet_points=[f.strip() for f in features if f.strip()],
            seo_keywords=keywords,
        )

    def generate_alt_text(
        self,
        base_caption: str,
        is_decorative: bool = False,
        max_length: int = 125,
    ) -> str:
        """Generate WCAG-friendly accessibility alt-text."""
        if is_decorative:
            return ""
        cleaned = base_caption.strip().rstrip(".")
        if cleaned.lower().startswith(("image of ", "photo of ", "picture of ")):
            result = cleaned
        else:
            result = cleaned
        return result[:max_length].rstrip()
