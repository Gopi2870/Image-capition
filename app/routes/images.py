"""Image intelligence analysis endpoints."""

import os
from flask import Blueprint, current_app, jsonify, request
from app.services.image_service import (
    assess_image_quality,
    classify_image_type,
    classify_scene,
    detect_objects,
    extract_dominant_colors,
    generate_alt_text,
    get_image_dimensions,
)
from app.utils.image_utils import validate_image_file

images_bp = Blueprint("images", __name__)


@images_bp.route("/images/analyze", methods=["POST"])
def analyze_image():
    """Analyze an uploaded image and return technical and semantic metadata."""
    image = request.files.get("image")
    validate_image_file(
        image,
        allowed_extensions=current_app.config["ALLOWED_EXTENSIONS"],
        max_width=current_app.config.get("MAX_IMAGE_WIDTH", 4096),
        max_height=current_app.config.get("MAX_IMAGE_HEIGHT", 4096),
    )

    upload_dir = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)
    image_path = os.path.join(upload_dir, "analyze.jpg")
    image.save(image_path)

    caption = request.form.get("caption", "")
    result = {
        "dimensions": get_image_dimensions(image_path),
        "quality": assess_image_quality(image_path),
        "dominant_colors": extract_dominant_colors(image_path),
        "image_type": classify_image_type(image_path),
    }
    if caption:
        result["objects"] = detect_objects(caption)
        result["scene"] = classify_scene(caption)
        result["alt_text"] = generate_alt_text(caption)

    return jsonify(result), 200
