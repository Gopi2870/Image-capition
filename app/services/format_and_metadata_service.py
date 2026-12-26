"""Image format conversion and metadata extraction service."""

import io
import os
from dataclasses import dataclass
from typing import Dict, Set

from PIL import Image


@dataclass
class ImageMetadataInfo:
    """Extracted technical metadata for an image."""

    width: int
    height: int
    format_name: str
    color_mode: str
    aspect_ratio: float
    file_size_bytes: int


class FormatAndMetadataService:
    """Converts images across formats and extracts technical metadata."""

    SUPPORTED_FORMATS: Set[str] = {"PNG", "JPEG", "WEBP", "BMP", "TIFF"}

    def convert(self, image_path: str, target_format: str, quality: int = 90) -> bytes:
        """Convert an image to target_format and return encoded bytes."""
        fmt = target_format.strip().upper()
        if fmt == "JPG":
            fmt = "JPEG"
        if fmt not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported target format: {target_format}")
        with Image.open(image_path) as img:
            out_img = img.convert("RGB") if fmt == "JPEG" else img
            buf = io.BytesIO()
            out_img.save(buf, format=fmt, quality=quality)
            return buf.getvalue()

    def extract_metadata(self, image_path: str) -> ImageMetadataInfo:
        """Extract dimensions, format, color mode, aspect ratio, and file size."""
        size_bytes = os.path.getsize(image_path) if os.path.exists(image_path) else 0
        with Image.open(image_path) as img:
            w, h = img.size
            ratio = round(w / h, 4) if h else 0.0
            return ImageMetadataInfo(
                width=w,
                height=h,
                format_name=img.format or "UNKNOWN",
                color_mode=img.mode,
                aspect_ratio=ratio,
                file_size_bytes=size_bytes,
            )
