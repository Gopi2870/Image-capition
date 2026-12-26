"""In-process publish/subscribe event bus for platform events."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List


@dataclass
class PlatformEvent:
    """Represents a published platform event."""

    event_type: str
    payload: Dict[str, Any]
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class EventBus:
    """Simple synchronous pub/sub event bus with error isolation."""

    def __init__(self) -> None:
        self._subscribers: Dict[str, List[Callable[[PlatformEvent], None]]] = {}
        self.history: List[PlatformEvent] = []

    def subscribe(self, event_type: str, handler: Callable[[PlatformEvent], None]) -> None:
        """Register a handler for an event_type."""
        self._subscribers.setdefault(event_type, []).append(handler)

    def publish(self, event_type: str, payload: Dict[str, Any]) -> int:
        """Publish an event to all subscribers, returning successful delivery count."""
        event = PlatformEvent(event_type=event_type, payload=payload)
        self.history.append(event)
        delivered = 0
        for handler in self._subscribers.get(event_type, []):
            try:
                handler(event)
                delivered += 1
            except Exception:
                continue
        return delivered
