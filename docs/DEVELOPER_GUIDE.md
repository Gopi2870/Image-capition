# Developer Guide

## Local Setup
1. Create a virtual environment and install dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```
2. Copy `.env.example` to `.env` and customize as needed.
3. Run the development server:
   ```bash
   python app.py
   ```

## Running Tests
```bash
pytest
```

## Architecture
- `app/__init__.py` — Flask application factory (`create_app`)
- `app/routes/` — Blueprints (`main`, `health`, `api`, `images`, `users`)
- `app/services/` — Business logic (`model_service`, `caption_service`, `hashtag_service`, `social_service`, `image_service`, `history_service`, `workspace_service`, `export_service`, `job_service`)
- `app/models/` — SQLAlchemy models (`CaptionHistory`, `ImageMetadata`, `Collection`, `User`)
