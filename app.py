from flask import Flask, render_template, request
from transformers import pipeline
import os

app = Flask(__name__)

caption_model = pipeline(
    "image-to-text",
    model="Salesforce/blip-image-captioning-base"
)

@app.route("/", methods=["GET", "POST"])
def home():

    caption = ""
    hashtags = ""

    if request.method == "POST":

        image = request.files["image"]

        os.makedirs("static/uploads", exist_ok=True)

        image_path = "static/uploads/upload.jpg"
        image.save(image_path)

        result = caption_model(image_path)

        caption = result[0]["generated_text"]

        hashtags = " ".join(
            "#" + word.replace(",", "")
            for word in caption.split()[:5]
        )

    return render_template(
        "index.html",
        caption=caption,
        hashtags=hashtags
    )

if __name__ == "__main__":
    app.run(debug=True)