"""Image upload and content validation utilities."""

from typing import Set
from PIL import Image, UnidentifiedImageError
from werkzeug.datastructures import FileStorage
from app.exceptions import ValidationError


def is_allowed_extension(filename: str, allowed_extensions: Set[str]) -> bool:
    """Return True if filename has an allowed image extension."""
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed_extensions


def validate_image_file(
    file_storage: FileStorage | None,
    allowed_extensions: Set[str],
    max_width: int = 4096,
    max_height: int = 4096,
) -> None:
    """Validate uploaded file presence, extension, actual image content, and dimensions."""
    if file_storage is None or not file_storage.filename:
        raise ValidationError("No image file provided.")

    if not is_allowed_extension(file_storage.filename, allowed_extensions):
        raise ValidationError(
            f"Unsupported file format. Allowed: {', '.join(sorted(allowed_extensions))}."
        )

    try:
        file_storage.stream.seek(0)
        with Image.open(file_storage.stream) as img:
            img.verify()

        file_storage.stream.seek(0)
        with Image.open(file_storage.stream) as img:
            width, height = img.size
            if width > max_width or height > max_height:
                raise ValidationError(
                    f"Image dimensions ({width}x{height}) exceed maximum allowed ({max_width}x{max_height})."
                )
    except ValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValidationError("Uploaded file is not a valid image.") from exc
    finally:
        file_storage.stream.seek(0)


def preprocess_image(
    image_path: str, max_size: tuple[int, int] = (1024, 1024)
) -> Image.Image:
    """Open an image, convert to RGB, and resize down if larger than max_size."""
    with Image.open(image_path) as img:
        rgb_img = img.convert("RGB")
        rgb_img.thumbnail(max_size, Image.Resampling.LANCZOS)
        return rgb_img.copy()
