"""SQLAlchemy models for persistent Dataset management."""

from datetime import datetime, timezone
from app.extensions import db


class DatasetModel(db.Model):
    """Persistent dataset container."""

    __tablename__ = "datasets"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False, unique=True)
    description = db.Column(db.Text, default="", nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    items = db.relationship(
        "DatasetItemModel", backref="dataset", lazy=True, cascade="all, delete-orphan"
    )


class DatasetItemModel(db.Model):
    """Persistent labeled image item within a dataset."""

    __tablename__ = "dataset_items"

    id = db.Column(db.Integer, primary_key=True)
    dataset_id = db.Column(db.Integer, db.ForeignKey("datasets.id"), nullable=False)
    image_path = db.Column(db.String(512), nullable=False)
    labels_json = db.Column(db.Text, default="[]", nullable=False)
    annotations_json = db.Column(db.Text, default="{}", nullable=False)
    review_status = db.Column(db.String(32), default="pending", nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
