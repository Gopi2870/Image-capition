"""SQLAlchemy model for persistent Batch Processing jobs."""

from datetime import datetime, timezone
from app.extensions import db


class BatchJobModel(db.Model):
    """Persistent batch processing job record."""

    __tablename__ = "batch_jobs"

    id = db.Column(db.Integer, primary_key=True)
    job_uuid = db.Column(db.String(64), nullable=False, unique=True)
    task_type = db.Column(db.String(64), nullable=False)
    status = db.Column(db.String(32), default="pending", nullable=False)
    total_items = db.Column(db.Integer, default=0, nullable=False)
    completed_items = db.Column(db.Integer, default=0, nullable=False)
    failed_items = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
