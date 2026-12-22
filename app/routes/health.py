"""Health check endpoints for liveness and readiness probes."""

from flask import Blueprint, jsonify
from app.services import caption_service

health_bp = Blueprint("health", __name__)


@health_bp.route("/health", methods=["GET"])
def health_check():
    """Liveness probe endpoint."""
    return jsonify({"status": "ok"}), 200


@health_bp.route("/health/ready", methods=["GET"])
def readiness_check():
    """Readiness probe endpoint."""
    model_loaded = caption_service._caption_model is not None
    return jsonify({"status": "ready", "model_loaded": model_loaded}), 200
