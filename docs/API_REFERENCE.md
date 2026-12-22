# API Reference

## Health & Monitoring
- `GET /health` — Liveness probe (`{"status": "ok"}`)
- `GET /health/ready` — Readiness probe (`{"status": "ready", "model_loaded": bool}`)
- `GET /metrics` — Uptime & model metrics

## Captioning & Image Intelligence
- `POST /api/v1/caption` — Multipart `image` upload; returns `captions`, `hashtags`, `category`.
- `GET /api/v1/history` — Returns recent caption history (`limit` query param, max 100).
- `POST /regenerate` — Regenerates caption for the last uploaded image.
- `POST /images/analyze` — Multipart `image` (+ optional `caption`); returns `dimensions`, `quality`, `dominant_colors`, `image_type`, and semantic fields.

## User & Workspace
- `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`
- `GET/PUT /users/profile`, `GET/PUT /users/preferences`, `GET /users/dashboard`
