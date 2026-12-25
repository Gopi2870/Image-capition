"""Integration tests for PersistentDatasetService."""

import pytest

from app.extensions import db
from app.services.persistent_dataset_service import PersistentDatasetService


@pytest.fixture(autouse=True)
def _setup_db(app):
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


def test_persistent_dataset_crud_split_and_coco(app):
    """PersistentDatasetService should support CRUD, filtering, splitting, COCO export, and cloning."""
    with app.app_context():
        svc = PersistentDatasetService()
        ds = svc.create_dataset("Urban Traffic", "Street scenes")
        for idx in range(10):
            svc.add_item(
                ds.id,
                f"img_{idx}.jpg",
                labels=["car", "road"] if idx % 2 == 0 else ["pedestrian"],
                review_status="approved" if idx < 5 else "pending",
            )

        assert len(svc.list_datasets()) == 1
        filtered = svc.query_items(ds.id, label="car", review_status="approved")
        assert filtered["total"] == 3

        splits = svc.split_dataset(ds.id, 0.7, 0.15, 0.15)
        assert len(splits["train"]) + len(splits["val"]) + len(splits["test"]) == 10

        coco = svc.export_coco(ds.id)
        assert len(coco["images"]) == 10
        assert len(coco["categories"]) == 3

        clone = svc.duplicate_dataset(ds.id, "Urban Traffic v2")
        assert len(clone.items) == 10

        svc.delete_dataset(ds.id)
        assert len(svc.list_datasets()) == 1
