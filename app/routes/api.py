"""Versioned REST API v1 endpoints."""

import os
from flask import Blueprint, current_app, jsonify, request
from app.services.caption_service import extract_hashtags, generate_captions
from app.services.hashtag_service import classify_caption_category
from app.services.history_service import get_recent_history
from app.utils.image_utils import validate_image_file

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")


@api_bp.route("/caption", methods=["POST"])
def api_caption():
    """Generate captions and hashtags for an uploaded image."""
    image = request.files.get("image")
    validate_image_file(
        image,
        allowed_extensions=current_app.config["ALLOWED_EXTENSIONS"],
        max_width=current_app.config.get("MAX_IMAGE_WIDTH", 4096),
        max_height=current_app.config.get("MAX_IMAGE_HEIGHT", 4096),
    )

    upload_dir = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)
    image_path = os.path.join(upload_dir, "api_upload.jpg")
    image.save(image_path)

    num_captions = int(request.form.get("num_captions", 1))
    captions = generate_captions(image_path, num_captions=num_captions)
    primary = captions[0] if captions else ""
    hashtags = extract_hashtags(primary, limit=current_app.config.get("HASHTAG_LIMIT", 5))
    return jsonify({
        "captions": captions,
        "hashtags": hashtags,
        "category": classify_caption_category(primary),
    }), 200


@api_bp.route("/history", methods=["GET"])
def api_history():
    """Return recent caption history records."""
    limit = min(int(request.args.get("limit", 20)), 100)
    items = [entry.to_dict() for entry in get_recent_history(limit=limit)]
    return jsonify({"items": items, "count": len(items)}), 200
