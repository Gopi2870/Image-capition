"""Image transformation and enhancement service using Pillow."""

import base64
import io
from dataclasses import dataclass
from typing import Optional, Tuple

from PIL import Image, ImageEnhance, ImageFilter, ImageOps


@dataclass
class TransformOptions:
    """Parameters for image transformation and enhancement."""

    brightness: float = 1.0
    contrast: float = 1.0
    sharpness: float = 1.0
    saturation: float = 1.0
    rotate_degrees: float = 0.0
    grayscale: bool = False
    auto_contrast: bool = False
    blur_radius: float = 0.0
    resize: Optional[Tuple[int, int]] = None


class ImageTransformService:
    """Applies non-destructive image transformations and enhancements."""

    def transform(
        self,
        image_path: str,
        options: TransformOptions,
        output_path: Optional[str] = None,
    ) -> bytes:
        """Apply transformations and return PNG bytes (optionally saving to output_path)."""
        with Image.open(image_path).convert("RGB") as img:
            result = img
            if options.resize:
                result = result.resize(options.resize, Image.Resampling.LANCZOS)
            if options.rotate_degrees:
                result = result.rotate(options.rotate_degrees, expand=True)
            if options.brightness != 1.0:
                result = ImageEnhance.Brightness(result).enhance(options.brightness)
            if options.contrast != 1.0:
                result = ImageEnhance.Contrast(result).enhance(options.contrast)
            if options.sharpness != 1.0:
                result = ImageEnhance.Sharpness(result).enhance(options.sharpness)
            if options.saturation != 1.0:
                result = ImageEnhance.Color(result).enhance(options.saturation)
            if options.auto_contrast:
                result = ImageOps.autocontrast(result)
            if options.grayscale:
                result = ImageOps.grayscale(result).convert("RGB")
            if options.blur_radius > 0.0:
                result = result.filter(ImageFilter.GaussianBlur(radius=options.blur_radius))

            buf = io.BytesIO()
            result.save(buf, format="PNG")
            data = buf.getvalue()
            if output_path:
                with open(output_path, "wb") as f:
                    f.write(data)
            return data

    def transform_to_base64(self, image_path: str, options: TransformOptions) -> str:
        """Apply transformations and return a base64-encoded PNG data URI."""
        raw = self.transform(image_path, options)
        encoded = base64.b64encode(raw).decode("ascii")
        return f"data:image/png;base64,{encoded}"
