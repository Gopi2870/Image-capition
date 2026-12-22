"""Integration tests for health check endpoints."""


def test_health_liveness(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_health_readiness(client):
    response = client.get("/health/ready")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "ready"
    assert isinstance(data["model_loaded"], bool)
