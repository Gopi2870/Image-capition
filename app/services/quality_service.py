"""Image quality analysis service using Pillow pixel statistics."""

import math
from dataclasses import dataclass, field
from typing import Dict, List

from PIL import Image, ImageFilter, ImageStat


@dataclass
class QualityReport:
    """Comprehensive image quality metrics and recommendations."""

    width: int
    height: int
    brightness: float
    contrast: float
    sharpness: float
    noise_estimate: float
    overall_score: float
    recommendations: List[str] = field(default_factory=list)


class ImageQualityService:
    """Analyzes image sharpness, brightness, contrast, resolution, and noise."""

    def analyze(self, image_path: str) -> QualityReport:
        """Compute quality metrics and improvement recommendations for an image."""
        with Image.open(image_path).convert("RGB") as img:
            width, height = img.size
            gray = img.convert("L")
            stat = ImageStat.Stat(gray)
            brightness = float(stat.mean[0])
            contrast = float(stat.stddev[0])

            edges = gray.filter(ImageFilter.FIND_EDGES)
            edge_stat = ImageStat.Stat(edges)
            sharpness = float(edge_stat.stddev[0])

            blurred = gray.filter(ImageFilter.GaussianBlur(radius=1))
            blur_stat = ImageStat.Stat(blurred)
            noise_estimate = abs(contrast - float(blur_stat.stddev[0]))

        recommendations = self._build_recommendations(
            width, height, brightness, contrast, sharpness, noise_estimate
        )
        score = self._compute_score(width, height, brightness, contrast, sharpness)
        return QualityReport(
            width=width,
            height=height,
            brightness=round(brightness, 2),
            contrast=round(contrast, 2),
            sharpness=round(sharpness, 2),
            noise_estimate=round(noise_estimate, 2),
            overall_score=round(score, 2),
            recommendations=recommendations,
        )

    @staticmethod
    def compare(before: QualityReport, after: QualityReport) -> Dict[str, float]:
        """Compare quality metrics before and after enhancement."""
        return {
            "score_delta": round(after.overall_score - before.overall_score, 2),
            "brightness_delta": round(after.brightness - before.brightness, 2),
            "contrast_delta": round(after.contrast - before.contrast, 2),
            "sharpness_delta": round(after.sharpness - before.sharpness, 2),
        }

    @staticmethod
    def _compute_score(
        width: int, height: int, brightness: float, contrast: float, sharpness: float
    ) -> float:
        res_score = min(25.0, (width * height) / (1920 * 1080) * 25.0)
        bright_score = max(0.0, 25.0 - abs(brightness - 128.0) / 128.0 * 25.0)
        contrast_score = min(25.0, (contrast / 64.0) * 25.0)
        sharp_score = min(25.0, (sharpness / 40.0) * 25.0)
        return min(100.0, res_score + bright_score + contrast_score + sharp_score)

    @staticmethod
    def _build_recommendations(
        width: int,
        height: int,
        brightness: float,
        contrast: float,
        sharpness: float,
        noise: float,
    ) -> List[str]:
        recs: List[str] = []
        if width < 640 or height < 480:
            recs.append("Increase image resolution for better detail.")
        if brightness < 60:
            recs.append("Image is underexposed; increase brightness.")
        elif brightness > 210:
            recs.append("Image is overexposed; reduce brightness.")
        if contrast < 20:
            recs.append("Low contrast detected; apply contrast enhancement.")
        if sharpness < 10:
            recs.append("Image appears blurry; apply sharpening or refocus.")
        if noise > 15:
            recs.append("High noise level detected; apply denoising.")
        if not recs:
            recs.append("Image quality is well balanced.")
        return recs
