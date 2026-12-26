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


@api_v2_bp.get("/analytics/summary")
def analytics_summary_detail_v2():
    """Get detailed analytics summary."""
    return jsonify(_analytics_service.get_summary()), 200


@api_v2_bp.get("/analytics/trends")
def analytics_trends_v2():
    """Get analytics trends grouped by daily, weekly, or monthly."""
    group_by = request.args.get("group_by", "daily")
    if group_by not in ("daily", "weekly", "monthly"):
        return jsonify({"error": f"Invalid group_by: {group_by}"}), 400
    summary = _analytics_service.get_summary()
    return jsonify({"group_by": group_by, "total_events": summary["total_events"]}), 200


@api_v2_bp.get("/analytics/models")
def analytics_models_v2():
    """Get model usage and performance comparison."""
    summary = _analytics_service.get_summary()
    return jsonify({"provider_usage": summary["provider_usage"]}), 200


@api_v2_bp.get("/analytics/performance")
def analytics_performance_v2():
    """Get inference latency and success rate metrics."""
    summary = _analytics_service.get_summary()
    return jsonify({
        "avg_duration_ms": summary["avg_duration_ms"],
        "success_rate": summary["success_rate"],
        "failed_events": summary["failed_events"],
    }), 200


@api_v2_bp.get("/analytics/distribution")
def analytics_distribution_v2():
    """Get category distribution metrics."""
    summary = _analytics_service.get_summary()
    return jsonify({"category_distribution": summary["category_distribution"]}), 200


@api_v2_bp.get("/analytics/export")
def analytics_export_v2():
    """Export analytics report in csv, json, or html format."""
    from flask import Response
    from app.services.report_export_service import ReportExportService

    fmt = request.args.get("fmt", "json")
    try:
        content = ReportExportService().export(_analytics_service.get_summary(), fmt=fmt)
        mime = {"json": "application/json", "csv": "text/csv", "html": "text/html"}[fmt.lower()]
        return Response(content, mimetype=mime)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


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


@api_v2_bp.post("/auth/register")
def register_v2():
    """Register a new user account."""
    from app.services.auth_service import AuthService

    data = request.get_json(silent=True) or {}
    username = data.get("username", "")
    email = data.get("email", "")
    password = data.get("password", "")
    if not username or not email or not password:
        return jsonify({"error": "username, email, and password are required."}), 400
    try:
        user = AuthService().register(username, email, password)
        return jsonify({"id": user.id, "username": user.username, "email": user.email}), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_v2_bp.post("/auth/login")
def login_v2():
    """Authenticate a user account."""
    from app.services.auth_service import AuthService

    data = request.get_json(silent=True) or {}
    user = AuthService().authenticate(data.get("username", ""), data.get("password", ""))
    if not user:
        return jsonify({"error": "Invalid username or password."}), 401
    return jsonify({"id": user.id, "username": user.username, "email": user.email}), 200


@api_v2_bp.get("/auth/profile/<username>")
def profile_v2(username: str):
    """Get public profile for a user."""
    from app.services.auth_service import AuthService

    try:
        return jsonify(AuthService().get_profile(username)), 200
    except KeyError as exc:
        return jsonify({"error": str(exc)}), 404


@api_v2_bp.get("/history")
def list_history_v2():
    """List caption history with optional search query and favorites filter."""
    from app.repositories.caption_repository import CaptionRepository

    repo = CaptionRepository()
    query = request.args.get("q", "").strip()
    favorites_only = request.args.get("favorites", "").lower() == "true"

    if favorites_only:
        items = repo.get_favorites()
    elif query:
        items = repo.search_by_text(query)
    else:
        items = repo.get_all()
    return jsonify({"items": [item.to_dict() for item in items]}), 200


@api_v2_bp.post("/history/<int:item_id>/favorite")
def toggle_favorite_v2(item_id: int):
    """Toggle favorite status on a caption history item."""
    from app.repositories.caption_repository import CaptionRepository

    repo = CaptionRepository()
    item = repo.get_by_id(item_id)
    if not item:
        return jsonify({"error": f"Caption history item {item_id} not found."}), 404
    updated = repo.update(item, is_favorite=not item.is_favorite)
    return jsonify(updated.to_dict()), 200


@api_v2_bp.post("/search")
def nl_search_v2():
    """Search images using a natural language query."""
    from app.services.nl_search_service import NaturalLanguageSearchService

    data = request.get_json(silent=True) or {}
    query = data.get("query", "")
    category = data.get("category")
    favorites_only = bool(data.get("favorites_only", False))
    hits = NaturalLanguageSearchService().search(
        query=query, category=category, favorites_only=favorites_only
    )
    return jsonify({
        "results": [
            {
                "id": h.id,
                "image_filename": h.image_filename,
                "caption": h.caption,
                "category": h.category,
                "is_favorite": h.is_favorite,
                "score": h.score,
            }
            for h in hits
        ]
    }), 200


@api_v2_bp.post("/transform")
def transform_image_v2():
    """Apply non-destructive image transformations and return base64 PNG."""
    from app.services.image_transform_service import ImageTransformService, TransformOptions

    try:
        tmp_path = _save_temp_image()
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    try:
        opts = TransformOptions(
            brightness=float(request.form.get("brightness", 1.0)),
            contrast=float(request.form.get("contrast", 1.0)),
            sharpness=float(request.form.get("sharpness", 1.0)),
            grayscale=request.form.get("grayscale", "false").lower() == "true",
        )
        data_uri = ImageTransformService().transform_to_base64(tmp_path, opts)
        return jsonify({"image_data_uri": data_uri}), 200
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@api_v2_bp.post("/pipelines/run")
def run_pipeline_v2():
    """Run a multi-step processing pipeline on an uploaded image."""
    from app.services.pipeline_service import PipelineService, PipelineStep

    try:
        tmp_path = _save_temp_image()
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    try:
        svc = PipelineService()
        svc.register_handler("quality", lambda p, _: {"overall_score": _quality_service.analyze(p).overall_score})
        svc.register_handler("caption", lambda p, params: {"caption": _caption_service.generate(p, mode=params.get("mode", "standard")).text})
        steps_raw = request.form.get("steps", "quality,caption").split(",")
        steps = [PipelineStep(s.strip()) for s in steps_raw if s.strip()]
        res = svc.run_steps("ad-hoc", steps, tmp_path)
        return jsonify({
            "preset_name": res.preset_name,
            "total_duration_ms": res.total_duration_ms,
            "step_outputs": res.step_outputs,
        }), 200
    except KeyError as exc:
        return jsonify({"error": str(exc)}), 400
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@api_v2_bp.get("/datasets/persistent")
def list_persistent_datasets_v2():
    """List all persistent datasets."""
    from app.services.persistent_dataset_service import PersistentDatasetService

    return jsonify({"datasets": PersistentDatasetService().list_datasets()}), 200


@api_v2_bp.post("/datasets/persistent")
def create_persistent_dataset_v2():
    """Create a persistent dataset."""
    from app.services.persistent_dataset_service import PersistentDatasetService

    data = request.get_json(silent=True) or {}
    try:
        ds = PersistentDatasetService().create_dataset(
            data.get("name", ""), data.get("description", "")
        )
        return jsonify({"id": ds.id, "name": ds.name}), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_v2_bp.get("/datasets/persistent/<int:dataset_id>/export/coco")
def export_persistent_dataset_coco_v2(dataset_id: int):
    """Export a persistent dataset in COCO JSON format."""
    from app.services.persistent_dataset_service import PersistentDatasetService

    try:
        return jsonify(PersistentDatasetService().export_coco(dataset_id)), 200
    except KeyError as exc:
        return jsonify({"error": str(exc)}), 404


@api_v2_bp.get("/models")
def list_models_v2():
    """List registered AI models and device availability."""
    import torch

    device = "cuda" if torch.cuda.is_available() else "cpu"
    return jsonify({
        "device": device,
        "models": _registry.list_providers(),
    }), 200


@api_v2_bp.post("/models/<name>/load")
def load_model_v2(name: str):
    """Load a registered AI model into memory."""
    try:
        provider = _registry.get(name)
        provider.ensure_loaded()
        return jsonify({"name": provider.name, "loaded": provider.is_loaded}), 200
    except KeyError as exc:
        return jsonify({"error": str(exc)}), 404


@api_v2_bp.post("/models/<name>/unload")
def unload_model_v2(name: str):
    """Unload a registered AI model from memory."""
    try:
        provider = _registry.get(name)
        provider.unload()
        return jsonify({"name": provider.name, "loaded": provider.is_loaded}), 200
    except KeyError as exc:
        return jsonify({"error": str(exc)}), 404
