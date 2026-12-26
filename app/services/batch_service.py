"""Batch image processing and background job management service."""

import csv
import io
import json
import uuid
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional


@dataclass
class BatchItem:
    """Single image item within a batch job."""

    image_path: str
    status: str = "pending"
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


@dataclass
class BatchJob:
    """Represents a batch processing job."""

    job_id: str
    task_type: str
    items: List[BatchItem] = field(default_factory=list)
    status: str = "pending"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    cancelled: bool = False

    @property
    def progress(self) -> float:
        """Return completion percentage (0.0 to 100.0)."""
        if not self.items:
            return 100.0
        done = sum(1 for i in self.items if i.status in ("completed", "failed"))
        return round((done / len(self.items)) * 100.0, 2)


class BatchProcessingService:
    """Manages multi-image batch jobs, retries, cancellation, and exports."""

    def __init__(self) -> None:
        self._jobs: Dict[str, BatchJob] = {}

    def create_job(self, task_type: str, image_paths: List[str]) -> BatchJob:
        """Create a new batch job for a list of image paths."""
        job_id = str(uuid.uuid4())
        items = [BatchItem(image_path=p) for p in image_paths]
        job = BatchJob(job_id=job_id, task_type=task_type, items=items)
        self._jobs[job_id] = job
        return job

    def get_job(self, job_id: str) -> BatchJob:
        """Retrieve a batch job by ID."""
        if job_id not in self._jobs:
            raise KeyError(f"Batch job '{job_id}' not found.")
        return self._jobs[job_id]

    def run_job(
        self,
        job_id: str,
        processor: Callable[[str], Dict[str, Any]],
    ) -> BatchJob:
        """Execute pending items in a batch job synchronously."""
        job = self.get_job(job_id)
        if job.cancelled:
            job.status = "cancelled"
            return job

        job.status = "running"
        for item in job.items:
            if job.cancelled:
                job.status = "cancelled"
                return job
            if item.status == "completed":
                continue
            try:
                item.result = processor(item.image_path)
                item.status = "completed"
                item.error = None
            except Exception as exc:
                item.status = "failed"
                item.error = str(exc)

        has_failures = any(i.status == "failed" for i in job.items)
        job.status = "completed_with_errors" if has_failures else "completed"
        return job

    def retry_failed(
        self,
        job_id: str,
        processor: Callable[[str], Dict[str, Any]],
    ) -> BatchJob:
        """Retry only failed items in a batch job."""
        job = self.get_job(job_id)
        for item in job.items:
            if item.status == "failed":
                item.status = "pending"
                item.error = None
        return self.run_job(job_id, processor)

    def cancel_job(self, job_id: str) -> BatchJob:
        """Cancel a batch job."""
        job = self.get_job(job_id)
        job.cancelled = True
        job.status = "cancelled"
        return job

    def export_json(self, job_id: str) -> str:
        """Export batch job results as JSON."""
        job = self.get_job(job_id)
        payload = {
            "job_id": job.job_id,
            "task_type": job.task_type,
            "status": job.status,
            "progress": job.progress,
            "items": [
                {
                    "image_path": i.image_path,
                    "status": i.status,
                    "result": i.result,
                    "error": i.error,
                }
                for i in job.items
            ],
        }
        return json.dumps(payload, indent=2)

    def export_csv(self, job_id: str) -> str:
        """Export batch job results as CSV."""
        job = self.get_job(job_id)
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["image_path", "status", "result", "error"])
        for item in job.items:
            writer.writerow(
                [
                    item.image_path,
                    item.status,
                    json.dumps(item.result) if item.result else "",
                    item.error or "",
                ]
            )
        return buf.getvalue()

    def export_zip(self, job_id: str) -> bytes:
        """Export batch job results as an in-memory ZIP archive."""
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("results.json", self.export_json(job_id))
            zf.writestr("results.csv", self.export_csv(job_id))
        return buf.getvalue()
