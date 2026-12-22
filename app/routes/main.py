"""Main UI routes for image captioning."""

import os
from flask import Blueprint, current_app, render_template, request
from app.services.caption_service import extract_hashtags, generate_caption

main_bp = Blueprint("main", __name__)


@main_bp.route("/", methods=["GET", "POST"])
def home():
    """Render the home page and handle image captioning requests."""
    caption = ""
    hashtags = ""

    if request.method == "POST":
        image = request.files.get("image")
        if image and image.filename:
            upload_dir = current_app.config["UPLOAD_FOLDER"]
            os.makedirs(upload_dir, exist_ok=True)
            image_path = os.path.join(upload_dir, "upload.jpg")
            image.save(image_path)

            caption = generate_caption(image_path)
            hashtags = extract_hashtags(
                caption, limit=current_app.config.get("HASHTAG_LIMIT", 5)
            )

    return render_template("index.html", caption=caption, hashtags=hashtags)
