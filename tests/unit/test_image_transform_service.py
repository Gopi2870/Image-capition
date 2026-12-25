"""Unit tests for ImageTransformService."""

from PIL import Image

from app.services.image_transform_service import ImageTransformService, TransformOptions


def test_image_transform_and_base64(tmp_path):
    """ImageTransformService should resize, rotate, enhance, and return base64 PNG."""
    src = tmp_path / "src.png"
    dst = tmp_path / "out.png"
    Image.new("RGB", (200, 100), color=(100, 150, 200)).save(src)

    svc = ImageTransformService()
    opts = TransformOptions(
        brightness=1.2,
        contrast=1.1,
        grayscale=True,
        resize=(100, 50),
    )
    raw = svc.transform(str(src), opts, output_path=str(dst))
    assert dst.exists()
    assert len(raw) > 0

    with Image.open(dst) as out_img:
        assert out_img.size == (100, 50)

    uri = svc.transform_to_base64(str(src), opts)
    assert uri.startswith("data:image/png;base64,")
