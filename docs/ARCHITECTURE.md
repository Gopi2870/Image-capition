# Architecture

## Current Baseline
Monolithic `app.py` serving `templates/index.html` and loading `Salesforce/blip-image-captioning-base` at import time.

## Target Batch 1 Architecture
```text
app/
├── __init__.py          # create_app() factory
├── config.py            # Config, DevelopmentConfig, TestingConfig, ProductionConfig
├── exceptions.py        # Custom exceptions & Flask error handlers
├── logging_config.py    # Centralized logging setup
├── routes/
│   ├── __init__.py
│   ├── main.py          # Main UI & caption routes
│   └── health.py        # /health & /health/ready endpoints
├── services/
│   ├── __init__.py
│   └── caption_service.py
└── utils/
    ├── __init__.py
    └── image_utils.py   # Upload & image content validation
tests/
├── conftest.py
├── unit/
└── integration/
app.py                   # Entrypoint
```
