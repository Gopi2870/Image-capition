"""Report export service for analytics summaries (CSV, JSON, HTML)."""

import csv
import io
import json
from datetime import datetime, timezone
from typing import Any, Dict, Optional


class ReportExportService:
    """Exports analytics dictionaries into CSV, JSON, or printable HTML."""

    def export(
        self,
        summary: Dict[str, Any],
        fmt: str = "json",
        filters: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Export summary data in the requested format."""
        fmt_lower = fmt.strip().lower()
        generated_at = datetime.now(timezone.utc).isoformat()
        payload = {
            "generated_at": generated_at,
            "filters": filters or {},
            "summary": summary,
        }
        if fmt_lower == "json":
            return json.dumps(payload, indent=2)
        if fmt_lower == "csv":
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(["metric", "value"])
            writer.writerow(["generated_at", generated_at])
            for k, v in summary.items():
                writer.writerow([k, json.dumps(v) if isinstance(v, (dict, list)) else v])
            return buf.getvalue()
        if fmt_lower == "html":
            rows = "".join(
                f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in summary.items()
            )
            return (
                "<!DOCTYPE html><html><head><meta charset='utf-8'>"
                "<title>Analytics Report</title></head><body>"
                f"<h1>Analytics Report</h1><p>Generated: {generated_at}</p>"
                f"<table border='1' cellpadding='6'>{rows}</table>"
                "</body></html>"
            )
        raise ValueError(f"Unsupported export format: {fmt}")
