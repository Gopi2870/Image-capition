"""Lightweight background job runner using ThreadPoolExecutor."""

from concurrent.futures import Future, ThreadPoolExecutor
from typing import Any, Callable
import uuid

_EXECUTOR = ThreadPoolExecutor(max_workers=2)
_JOBS: dict[str, Future] = {}


def submit_job(fn: Callable[..., Any], *args: Any, **kwargs: Any) -> str:
    """Submit a callable to run asynchronously and return its job ID."""
    job_id = str(uuid.uuid4())
    _JOBS[job_id] = _EXECUTOR.submit(fn, *args, **kwargs)
    return job_id


def get_job_status(job_id: str) -> dict:
    """Return the status and result/error of a submitted job."""
    future = _JOBS.get(job_id)
    if future is None:
        return {"job_id": job_id, "status": "not_found"}
    if not future.done():
        return {"job_id": job_id, "status": "running"}
    exc = future.exception()
    if exc is not None:
        return {"job_id": job_id, "status": "failed", "error": str(exc)}
    return {"job_id": job_id, "status": "completed", "result": future.result()}
