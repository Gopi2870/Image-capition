"""Health check and monitoring endpoints."""

import time
from flask import Blueprint, jsonify
from app.services import caption_service

health_bp = Blueprint("health", __name__)
_START_TIME = time.monotonic()


@health_bp.route("/health", methods=["GET"])
def health_check():
    """Liveness probe endpoint."""
    return jsonify({"status": "ok"}), 200


@health_bp.route("/health/ready", methods=["GET"])
def readiness_check():
    """Readiness probe endpoint."""
    model_loaded = caption_service._caption_model is not None
    return jsonify({"status": "ready", "model_loaded": model_loaded}), 200


@health_bp.route("/metrics", methods=["GET"])
def metrics():
    """Return basic application uptime and model metrics."""
    uptime_seconds = round(time.monotonic() - _START_TIME, 2)
    return jsonify({
        "uptime_seconds": uptime_seconds,
        "model_loaded": caption_service._caption_model is not None,
    }), 200
