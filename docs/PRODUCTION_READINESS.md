# Production Readiness Checklist

- [x] Modular Flask application factory (`create_app`)
- [x] Environment-driven configuration (`app/config.py`, `.env.example`)
- [x] Centralized logging & global error handlers
- [x] Image upload & content validation
- [x] Lazy BLIP model loading, caching, CPU/GPU detection, and `torch.inference_mode()`
- [x] Health (`/health`, `/health/ready`) and monitoring (`/metrics`) endpoints
- [x] Gunicorn (`wsgi.py`), `Dockerfile`, `render.yaml`, and GitHub Actions CI
- [x] Automated unit, integration, and end-to-end test suite
