"""Unit tests for FormatAndMetadataService."""

import pytest
from PIL import Image

from app.services.format_and_metadata_service import FormatAndMetadataService


def test_format_conversion_and_metadata(tmp_path):
    """FormatAndMetadataService should convert formats and extract metadata."""
    src = tmp_path / "sample.png"
    Image.new("RGB", (400, 200), color="gold").save(src, format="PNG")

    svc = FormatAndMetadataService()
    meta = svc.extract_metadata(str(src))
    assert meta.width == 400
    assert meta.height == 200
    assert meta.aspect_ratio == 2.0
    assert meta.file_size_bytes > 0

    webp_bytes = svc.convert(str(src), "WEBP")
    assert len(webp_bytes) > 0

    with pytest.raises(ValueError):
        svc.convert(str(src), "EXE")
