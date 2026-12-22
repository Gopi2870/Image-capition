"""Main UI routes for image captioning."""

import os
from flask import Blueprint, render_template, request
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
            os.makedirs("static/uploads", exist_ok=True)
            image_path = "static/uploads/upload.jpg"
            image.save(image_path)

            caption = generate_caption(image_path)
            hashtags = extract_hashtags(caption)

    return render_template("index.html", caption=caption, hashtags=hashtags)
