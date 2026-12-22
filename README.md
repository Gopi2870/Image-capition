# AI Image Caption Generator

A Flask web application that uses Hugging Face's `Salesforce/blip-image-captioning-base` model to automatically generate natural-language captions and hashtags for uploaded images.

## Features

- **AI-Powered Image Captioning**: Uses the BLIP (`Salesforce/blip-image-captioning-base`) `image-to-text` pipeline via `transformers`.
- **Automatic Hashtag Generation**: Extracts relevant hashtags from the generated caption.
- **Modern Web UI**: Dark-mode glassmorphic interface with drag-and-drop upload, instant image preview, loading state, and one-click copy buttons for captions and hashtags.

## Project Structure

```text
AI IMAGE GENERATOR CAPTION/
├── app.py                  # Flask server and BLIP captioning pipeline
├── templates/
│   └── index.html          # Frontend UI
└── static/
    └── uploads/            # Uploaded images directory
```

## Prerequisites

- Python 3.12+
- `pip`

## Installation

Install the required dependencies:

```bash
pip install flask transformers torch pillow
```

## Running the Application

1. Start the Flask server:

   ```bash
   python app.py
   ```

   > **Note:** On the first run, `transformers` will download the `Salesforce/blip-image-captioning-base` model weights, which may take a few moments.

2. Open your browser and navigate to:

   ```text
   http://127.0.0.1:5000
   ```
