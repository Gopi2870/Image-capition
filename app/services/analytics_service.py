"""Analytics service for tracking platform usage, timings, and model metrics."""

import json
from collections import Counter
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class ProcessingEvent:
    """Represents a single AI processing event."""

    task_type: str
    provider: str
    duration_ms: float
    success: bool
    category: str = "general"


class AnalyticsService:
    """Aggregates captioning, model performance, and failure analytics."""

    def __init__(self) -> None:
        self._events: List[ProcessingEvent] = []

    def record_event(self, event: ProcessingEvent) -> None:
        """Record a processing event."""
        self._events.append(event)

    def get_summary(self) -> Dict[str, Any]:
        """Compute overall platform analytics summary."""
        total = len(self._events)
        failed = sum(1 for e in self._events if not e.success)
        avg_ms = (
            round(sum(e.duration_ms for e in self._events) / total, 2) if total else 0.0
        )
        by_category = dict(Counter(e.category for e in self._events))
        by_provider = dict(Counter(e.provider for e in self._events))
        return {
            "total_events": total,
            "failed_events": failed,
            "success_rate": round(((total - failed) / total) * 100.0, 2) if total else 100.0,
            "avg_duration_ms": avg_ms,
            "category_distribution": by_category,
            "provider_usage": by_provider,
        }

    def export_report_json(self) -> str:
        """Export analytics summary as JSON."""
        return json.dumps(self.get_summary(), indent=2)
