"""Unit tests for ImageQualityService."""

from PIL import Image, ImageDraw

from app.services.quality_service import ImageQualityService


def test_quality_analysis_and_comparison(tmp_path):
    """ImageQualityService should compute metrics, recommendations, and comparisons."""
    dark_path = tmp_path / "dark.png"
    bright_path = tmp_path / "bright.png"

    Image.new("RGB", (320, 240), color=(15, 15, 15)).save(dark_path)
    img = Image.new("RGB", (1280, 720), color=(128, 128, 128))
    draw = ImageDraw.Draw(img)
    draw.rectangle([100, 100, 500, 500], fill=(240, 240, 240), outline=(10, 10, 10))
    img.save(bright_path)

    service = ImageQualityService()
    r1 = service.analyze(str(dark_path))
    r2 = service.analyze(str(bright_path))

    assert r1.brightness < 30
    assert any("underexposed" in rec.lower() for rec in r1.recommendations)
    assert r2.overall_score > r1.overall_score

    diff = service.compare(r1, r2)
    assert diff["score_delta"] > 0
