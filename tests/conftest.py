"""Shared pytest fixtures."""

import io
import pytest
from PIL import Image
from app import create_app


@pytest.fixture
def app(tmp_path):
    """Create a Flask application configured for testing."""
    application = create_app("testing")
    application.config["UPLOAD_FOLDER"] = str(tmp_path / "uploads")
    return application


@pytest.fixture
def client(app):
    """Return a Flask test client."""
    return app.test_client()


@pytest.fixture
def sample_image_bytes():
    """Return valid in-memory PNG image bytes."""
    buf = io.BytesIO()
    img = Image.new("RGB", (64, 64), color=(100, 150, 200))
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf
