"""Natural language image search service over persisted captions and metadata."""

from dataclasses import dataclass
from typing import List, Optional

from app.models.caption import CaptionHistory


@dataclass
class SearchHit:
    """Ranked search result for natural language image queries."""

    id: int
    image_filename: str
    caption: str
    category: str
    is_favorite: bool
    score: float


class NaturalLanguageSearchService:
    """Searches stored image captions using tokenized natural-language queries."""

    def search(
        self,
        query: str,
        category: Optional[str] = None,
        favorites_only: bool = False,
        limit: int = 20,
    ) -> List[SearchHit]:
        """Rank CaptionHistory records by token overlap with the query."""
        tokens = [t.strip(".,!?").lower() for t in query.split() if len(t.strip()) > 1]
        q = CaptionHistory.query
        if category:
            q = q.filter(CaptionHistory.category == category)
        if favorites_only:
            q = q.filter(CaptionHistory.is_favorite.is_(True))

        records = q.all()
        hits: List[SearchHit] = []
        for rec in records:
            text_lower = f"{rec.caption} {rec.hashtags} {rec.category}".lower()
            if not tokens:
                score = 1.0
            else:
                matches = sum(1 for tok in tokens if tok in text_lower)
                if matches == 0:
                    continue
                score = round(matches / len(tokens), 3)
            hits.append(
                SearchHit(
                    id=rec.id,
                    image_filename=rec.image_filename,
                    caption=rec.caption,
                    category=rec.category,
                    is_favorite=rec.is_favorite,
                    score=score,
                )
            )
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:limit]
