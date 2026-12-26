"""Unit tests for EventBus."""

from app.services.event_bus import EventBus


def test_event_bus_publish_and_error_isolation():
    """EventBus should deliver events to healthy subscribers even if one fails."""
    bus = EventBus()
    received = []

    def bad_handler(_evt):
        raise RuntimeError("boom")

    def good_handler(evt):
        received.append(evt.payload["id"])

    bus.subscribe("batch.completed", bad_handler)
    bus.subscribe("batch.completed", good_handler)

    delivered = bus.publish("batch.completed", {"id": "job-42"})
    assert delivered == 1
    assert received == ["job-42"]
    assert len(bus.history) == 1
