"""Unit tests for DatasetService and AnalyticsService."""

import json
import pytest

from app.services.analytics_service import AnalyticsService, ProcessingEvent
from app.services.dataset_service import DatasetService


def test_dataset_workflow_and_export():
    """DatasetService should create datasets, add/review items, search, and export."""
    ds_service = DatasetService()
    ds = ds_service.create_dataset("Street Scenes", "Urban photography")
    item = ds_service.add_item(ds.dataset_id, "street1.jpg", labels=["urban", "car"])
    ds_service.review_item(ds.dataset_id, item.item_id, "approved")

    assert len(ds_service.search_items(ds.dataset_id, "urb")) == 1
    stats = ds_service.get_statistics(ds.dataset_id)
    assert stats["approved"] == 1
    assert stats["total_items"] == 1

    exported = json.loads(ds_service.export_json(ds.dataset_id))
    assert exported["name"] == "Street Scenes"

    with pytest.raises(ValueError):
        ds_service.review_item(ds.dataset_id, item.item_id, "unknown")


def test_analytics_summary_and_export():
    """AnalyticsService should aggregate events, timings, and failure rates."""
    analytics = AnalyticsService()
    analytics.record_event(ProcessingEvent("caption", "blip-base", 120.0, True, "nature"))
    analytics.record_event(ProcessingEvent("caption", "mock-vision", 20.0, False, "urban"))

    summary = analytics.get_summary()
    assert summary["total_events"] == 2
    assert summary["failed_events"] == 1
    assert summary["success_rate"] == 50.0
    assert summary["avg_duration_ms"] == 70.0
    assert json.loads(analytics.export_report_json())["total_events"] == 2
