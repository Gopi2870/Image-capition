"""Unit tests for BatchProcessingService."""

import io
import json
import zipfile

from app.services.batch_service import BatchProcessingService


def test_batch_job_run_retry_and_export():
    """BatchProcessingService should run jobs, retry failures, and export JSON/CSV/ZIP."""
    service = BatchProcessingService()
    job = service.create_job("caption", ["a.jpg", "bad.jpg", "c.jpg"])

    def flaky_processor(path: str):
        if "bad" in path:
            raise RuntimeError("Corrupt image")
        return {"caption": f"Caption for {path}"}

    service.run_job(job.job_id, flaky_processor)
    assert job.status == "completed_with_errors"
    assert job.progress == 100.0

    # Retry with a working processor
    service.retry_failed(job.job_id, lambda p: {"caption": f"Recovered {p}"})
    assert job.status == "completed"

    parsed = json.loads(service.export_json(job.job_id))
    assert len(parsed["items"]) == 3
    assert "image_path,status,result,error" in service.export_csv(job.job_id)

    zip_bytes = service.export_zip(job.job_id)
    with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zf:
        assert set(zf.namelist()) == {"results.json", "results.csv"}


def test_batch_job_cancel():
    """Cancelling a job should prevent execution."""
    service = BatchProcessingService()
    job = service.create_job("classify", ["a.jpg", "b.jpg"])
    service.cancel_job(job.job_id)
    service.run_job(job.job_id, lambda p: {"label": "nature"})
    assert job.status == "cancelled"
