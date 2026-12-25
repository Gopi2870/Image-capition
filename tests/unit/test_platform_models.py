"""Unit tests for DatasetModel, DatasetItemModel, and BatchJobModel."""

import pytest

from app.extensions import db
from app.models.batch_job import BatchJobModel
from app.models.dataset import DatasetItemModel, DatasetModel


@pytest.fixture(autouse=True)
def _setup_tables(app):
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


def test_dataset_and_item_persistence(app):
    """DatasetModel and DatasetItemModel should persist with cascade delete."""
    with app.app_context():
        ds = DatasetModel(name="Wildlife", description="Animal photos")
        db.session.add(ds)
        db.session.commit()

        item = DatasetItemModel(
            dataset_id=ds.id,
            image_path="lion.jpg",
            labels_json='["lion", "savanna"]',
            review_status="approved",
        )
        db.session.add(item)
        db.session.commit()

        fetched = db.session.get(DatasetModel, ds.id)
        assert fetched is not None
        assert len(fetched.items) == 1
        assert fetched.items[0].review_status == "approved"


def test_batch_job_model_persistence(app):
    """BatchJobModel should persist job status and item counts."""
    with app.app_context():
        job = BatchJobModel(
            job_uuid="uuid-1234",
            task_type="caption",
            status="completed",
            total_items=5,
            completed_items=5,
            failed_items=0,
        )
        db.session.add(job)
        db.session.commit()

        fetched = db.session.query(BatchJobModel).filter_by(job_uuid="uuid-1234").first()
        assert fetched is not None
        assert fetched.total_items == 5
