"""Versioned REST API v2 endpoints for the AI Image Intelligence Platform."""

import os
import tempfile
from flask import Blueprint, jsonify, request

from app.services.advanced_caption_service import AdvancedCaptionService
from app.services.analytics_service import AnalyticsService, ProcessingEvent
from app.services.batch_service import BatchProcessingService
from app.services.classification_service import ClassificationService
from app.services.dataset_service import DatasetService
from app.services.model_registry import MockVisionProvider, ModelRegistry
from app.services.multilingual_service import MultilingualService
from app.services.object_detection_service import ObjectDetectionService
from app.services.ocr_service import OCRService
from app.services.quality_service import ImageQualityService

api_v2_bp = Blueprint("api_v2", __name__, url_prefix="/api/v2")

_registry = ModelRegistry()
_registry.register(MockVisionProvider(), default=True)
_caption_service = AdvancedCaptionService(_registry)
_detection_service = ObjectDetectionService()
_ocr_service = OCRService()
_classification_service = ClassificationService()
_quality_service = ImageQualityService()
_batch_service = BatchProcessingService()
_multilingual_service = MultilingualService()
_dataset_service = DatasetService()
_analytics_service = AnalyticsService()


def _save_temp_image() -> str:
    """Save uploaded 'image' file to a temporary path and return it."""
    file = request.files.get("image")
    if file is None:
        raise ValueError("Missing 'image' file in multipart request.")
    suffix = os.path.splitext(file.filename or "upload.png")[1] or ".png"
    fd, tmp_path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    file.save(tmp_path)
    return tmp_path


@api_v2_bp.get("/providers")
def list_providers():
    """List registered AI vision providers."""
    return jsonify({"providers": _registry.list_providers()}), 200


@api_v2_bp.post("/captions/generate")
def generate_caption_v2():
    """Generate a styled caption for an uploaded image."""
    try:
        tmp_path = _save_temp_image()
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    try:
        length = request.form.get("length", "medium")
        mode = request.form.get("mode", "standard")
        provider = request.form.get("provider")
        res = _caption_service.generate(tmp_path, length=length, mode=mode, provider_name=provider)
        _analytics_service.record_event(ProcessingEvent("caption", res.provider, 15.0, True))
        return jsonify({
            "caption": res.text,
            "confidence": res.confidence,
            "provider": res.provider,
            "mode": res.mode,
            "length": res.length,
        }), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@api_v2_bp.post("/captions/variants")
def generate_variants_v2():
    """Generate short, medium, and detailed caption variants."""
    try:
        tmp_path = _save_temp_image()
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    try:
        mode = request.form.get("mode", "standard")
        variants = _caption_service.generate_variants(tmp_path, mode=mode)
        return jsonify({
            k: {"caption": v.text, "confidence": v.confidence, "provider": v.provider}
            for k, v in variants.items()
        }), 200
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@api_v2_bp.post("/detect")
def detect_objects_v2():
    """Detect objects in an uploaded image."""
    try:
        tmp_path = _save_temp_image()
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    try:
        min_conf = float(request.form.get("min_confidence", 0.5))
        res = _detection_service.detect_objects(tmp_path, min_confidence=min_conf)
        return jsonify({
            "counts": res.count_by_label(),
            "objects": [
                {
                    "label": o.label,
                    "confidence": o.confidence,
                    "bbox": [o.bbox.x1, o.bbox.y1, o.bbox.x2, o.bbox.y2],
                }
                for o in res.objects
            ],
        }), 200
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@api_v2_bp.post("/ocr")
def extract_ocr_v2():
    """Extract text from an uploaded image."""
    try:
        tmp_path = _save_temp_image()
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    try:
        language = request.form.get("language", "en")
        mode = request.form.get("mode", "general")
        res = _ocr_service.extract_text(tmp_path, language=language, mode=mode)
        return jsonify({
            "full_text": res.full_text,
            "word_count": res.word_count(),
            "language": res.language,
            "mode": res.mode,
        }), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@api_v2_bp.post("/classify")
def classify_image_v2():
    """Classify an uploaded image."""
    try:
        tmp_path = _save_temp_image()
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    try:
        top_k = int(request.form.get("top_k", 3))
        res = _classification_service.classify_image(tmp_path, top_k=top_k)
        return jsonify({
            "predictions": [
                {"label": p.label, "confidence": p.confidence} for p in res.predictions
            ]
        }), 200
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@api_v2_bp.post("/quality")
def analyze_quality_v2():
    """Analyze image quality metrics."""
    try:
        tmp_path = _save_temp_image()
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    try:
        report = _quality_service.analyze(tmp_path)
        return jsonify({
            "width": report.width,
            "height": report.height,
            "brightness": report.brightness,
            "contrast": report.contrast,
            "sharpness": report.sharpness,
            "noise_estimate": report.noise_estimate,
            "overall_score": report.overall_score,
            "recommendations": report.recommendations,
        }), 200
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@api_v2_bp.post("/translate")
def translate_caption_v2():
    """Translate a caption into a target language."""
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    target_lang = data.get("target_lang", "es")
    if not text:
        return jsonify({"error": "Missing 'text' field."}), 400
    try:
        res = _multilingual_service.translate_caption(text, target_lang=target_lang)
        return jsonify({
            "translated_text": res.translated_text,
            "target_lang": res.target_lang,
            "provider": res.provider,
        }), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_v2_bp.post("/datasets")
def create_dataset_v2():
    """Create a new dataset."""
    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()
    if not name:
        return jsonify({"error": "Dataset 'name' is required."}), 400
    ds = _dataset_service.create_dataset(name, data.get("description", ""))
    return jsonify({"dataset_id": ds.dataset_id, "name": ds.name}), 201


@api_v2_bp.get("/datasets/<dataset_id>/stats")
def dataset_stats_v2(dataset_id: str):
    """Get statistics for a dataset."""
    try:
        return jsonify(_dataset_service.get_statistics(dataset_id)), 200
    except KeyError as exc:
        return jsonify({"error": str(exc)}), 404


@api_v2_bp.get("/analytics")
def analytics_summary_v2():
    """Get platform analytics summary."""
    return jsonify(_analytics_service.get_summary()), 200


@api_v2_bp.post("/batch")
def create_batch_job_v2():
    """Create and run a batch processing job."""
    data = request.get_json(silent=True) or {}
    task_type = data.get("task_type", "caption")
    image_paths = data.get("image_paths", [])
    if not isinstance(image_paths, list) or not image_paths:
        return jsonify({"error": "'image_paths' must be a non-empty list."}), 400
    job = _batch_service.create_job(task_type, image_paths)
    _batch_service.run_job(job.job_id, lambda p: {"processed": p, "task": task_type})
    return jsonify({
        "job_id": job.job_id,
        "status": job.status,
        "progress": job.progress,
    }), 201


@api_v2_bp.get("/batch/<job_id>")
def get_batch_job_v2(job_id: str):
    """Get batch job status and progress."""
    try:
        job = _batch_service.get_job(job_id)
        return jsonify({
            "job_id": job.job_id,
            "task_type": job.task_type,
            "status": job.status,
            "progress": job.progress,
            "total_items": len(job.items),
        }), 200
    except KeyError as exc:
        return jsonify({"error": str(exc)}), 404


@api_v2_bp.post("/batch/<job_id>/cancel")
def cancel_batch_job_v2(job_id: str):
    """Cancel a batch job."""
    try:
        job = _batch_service.cancel_job(job_id)
        return jsonify({"job_id": job.job_id, "status": job.status}), 200
    except KeyError as exc:
        return jsonify({"error": str(exc)}), 404


@api_v2_bp.get("/batch/<job_id>/export/<fmt>")
def export_batch_job_v2(job_id: str, fmt: str):
    """Export batch job results in json, csv, or zip format."""
    from flask import Response

    try:
        fmt_lower = fmt.lower()
        if fmt_lower == "json":
            return Response(_batch_service.export_json(job_id), mimetype="application/json")
        if fmt_lower == "csv":
            return Response(_batch_service.export_csv(job_id), mimetype="text/csv")
        if fmt_lower == "zip":
            return Response(_batch_service.export_zip(job_id), mimetype="application/zip")
        return jsonify({"error": f"Unsupported export format: {fmt}"}), 400
    except KeyError as exc:
        return jsonify({"error": str(exc)}), 404
