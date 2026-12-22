# Project Audit

## 1. Repository Baseline
- **Repository**: `https://github.com/Gopi2870/Image-capition`
- **Base Branch**: `main` (`748f9d3`)
- **Existing Files**:
  - `app.py` (43 lines): Monolithic Flask application with global `pipeline("image-to-text", model="Salesforce/blip-image-captioning-base")` initialization and a single `/` route.
  - `templates/index.html` (492 lines): Dark-mode glassmorphic UI with drag-and-drop upload, client-side preview, loading state, and copy buttons.
  - `README.md` (52 lines): Basic setup and run instructions.
  - `.gitignore`: Ignores `__pycache__/`, `.env`, `static/uploads/*`, `.pytest_cache/`, etc.

## 2. Current Architecture
- Single-file Flask app (`app.py`) with no application factory (`create_app()`).
- Model is loaded at module import time (`caption_model = pipeline(...)`), which blocks imports and makes testing without downloading weights difficult.
- No configuration management, centralized logging, or structured error handling.

## 3. Identified Gaps & Bugs
1. **No Upload Validation**: `request.files["image"]` is saved directly to `static/uploads/upload.jpg` without checking if the file is present, empty, an allowed format, or valid image content.
2. **Hardcoded Paths & Config**: `static/uploads/upload.jpg` overwrites the same file on every request; `debug=True` is hardcoded.
3. **No Automated Tests**: Zero unit or integration tests exist.
4. **No Health Check Endpoint**: No `/health` endpoint for monitoring or readiness probes.
5. **No Dependency Pinning**: No `requirements.txt` or `requirements-dev.txt`.
