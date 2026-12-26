"""Integration tests for AI Model Management Dashboard and API v2."""


def test_models_dashboard_and_lifecycle_api(client):
    """GET /models and /api/v2/models/* lifecycle endpoints should work."""
    ui = client.get("/models")
    assert ui.status_code == 200
    assert "AI Model Management Dashboard" in ui.get_data(as_text=True)

    list_resp = client.get("/api/v2/models")
    assert list_resp.status_code == 200
    data = list_resp.get_json()
    assert data["device"] in ("cpu", "cuda")
    assert len(data["models"]) >= 1

    load_resp = client.post("/api/v2/models/mock-vision/load")
    assert load_resp.status_code == 200
    assert load_resp.get_json()["loaded"] is True

    unload_resp = client.post("/api/v2/models/mock-vision/unload")
    assert unload_resp.status_code == 200
    assert unload_resp.get_json()["loaded"] is False
