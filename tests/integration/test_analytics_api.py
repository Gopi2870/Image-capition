"""Integration tests for Advanced Analytics Dashboard and API v2."""


def test_analytics_dashboard_and_api_endpoints(client):
    """GET /analytics and /api/v2/analytics/* endpoints should return valid responses."""
    ui = client.get("/analytics")
    assert ui.status_code == 200
    assert "Advanced Analytics Dashboard" in ui.get_data(as_text=True)

    for path in (
        "/api/v2/analytics/summary",
        "/api/v2/analytics/trends?group_by=weekly",
        "/api/v2/analytics/models",
        "/api/v2/analytics/performance",
        "/api/v2/analytics/distribution",
    ):
        resp = client.get(path)
        assert resp.status_code == 200, f"{path} failed"

    bad_trend = client.get("/api/v2/analytics/trends?group_by=hourly")
    assert bad_trend.status_code == 400

    for fmt in ("json", "csv", "html"):
        exp = client.get(f"/api/v2/analytics/export?fmt={fmt}")
        assert exp.status_code == 200

    bad_exp = client.get("/api/v2/analytics/export?fmt=xml")
    assert bad_exp.status_code == 400
