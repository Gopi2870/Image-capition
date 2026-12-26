"""Main UI routes for image captioning."""

import os
from flask import Blueprint, current_app, jsonify, render_template, request
from app.exceptions import ValidationError
from app.services.caption_service import extract_hashtags, generate_caption, generate_captions
from app.utils.image_utils import validate_image_file

main_bp = Blueprint("main", __name__)


@main_bp.get("/platform")
def platform_workspace():
    """Render the unified AI Image Intelligence Platform workspace."""
    return render_template("platform.html")


@main_bp.get("/studio")
def annotation_studio():
    """Render the Visual Image Annotation Studio."""
    return render_template("studio.html")


@main_bp.get("/datasets")
def datasets_studio():
    """Render the Dataset Management Studio."""
    return render_template("datasets.html")


@main_bp.get("/models")
def models_dashboard():
    """Render the AI Model Management Dashboard."""
    return render_template("models.html")


@main_bp.get("/analytics")
def analytics_dashboard():
    """Render the Advanced Analytics Dashboard."""
    return render_template("analytics.html")


@main_bp.get("/batch")
def batch_dashboard():
    """Render the Batch Queue Dashboard."""
    return render_template("batch.html")


@main_bp.get("/similarity")
def similarity_explorer():
    """Render the Image Similarity Explorer."""
    return render_template("similarity.html")


@main_bp.route("/", methods=["GET", "POST"])
def home():
    """Render the home page and handle image captioning requests."""
    caption = ""
    hashtags = ""

    if request.method == "POST":
        image = request.files.get("image")
        validate_image_file(
            image,
            allowed_extensions=current_app.config["ALLOWED_EXTENSIONS"],
            max_width=current_app.config.get("MAX_IMAGE_WIDTH", 4096),
            max_height=current_app.config.get("MAX_IMAGE_HEIGHT", 4096),
        )

        upload_dir = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(upload_dir, exist_ok=True)
        image_path = os.path.join(upload_dir, "upload.jpg")
        image.save(image_path)

        caption = generate_caption(image_path)
        hashtags = extract_hashtags(
            caption, limit=current_app.config.get("HASHTAG_LIMIT", 5)
        )

    return render_template("index.html", caption=caption, hashtags=hashtags)


@main_bp.route("/regenerate", methods=["POST"])
def regenerate():
    """Regenerate a caption for the most recently uploaded image."""
    image_path = os.path.join(current_app.config["UPLOAD_FOLDER"], "upload.jpg")
    if not os.path.exists(image_path):
        raise ValidationError("No uploaded image found to regenerate caption.")

    captions = generate_captions(image_path, do_sample=True, temperature=1.1)
    caption = captions[0]
    hashtags = extract_hashtags(
        caption, limit=current_app.config.get("HASHTAG_LIMIT", 5)
    )
    return jsonify({"caption": caption, "hashtags": hashtags}), 200
