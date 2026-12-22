"""Service for generating downloadable caption reports."""

import csv
import io
import json
from app.exceptions import ValidationError


def generate_caption_report(entries: list[dict], fmt: str = "json") -> str:
    """Generate a downloadable report of caption entries in JSON or CSV format."""
    fmt_lower = fmt.lower().strip()
    if fmt_lower == "json":
        return json.dumps({"count": len(entries), "entries": entries}, indent=2)
    if fmt_lower == "csv":
        output = io.StringIO()
        fieldnames = ["id", "image_filename", "caption", "hashtags", "category", "is_favorite"]
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(entries)
        return output.getvalue()
    raise ValidationError(f"Unsupported report format: {fmt}")
