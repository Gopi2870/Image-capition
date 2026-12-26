"""Integration tests for Dataset Management UI and persistent API v2."""

import pytest

from app.extensions import db
from app.models.dataset import DatasetItemModel, DatasetModel  # noqa: F401


@pytest.fixture(autouse=True)
def _setup_db(app):
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


def test_datasets_ui_and_persistent_api(client):
    """GET /datasets and /api/v2/datasets/persistent should work end-to-end."""
    ui_resp = client.get("/datasets")
    assert ui_resp.status_code == 200
    assert "Dataset Management Studio" in ui_resp.get_data(as_text=True)

    create_resp = client.post(
        "/api/v2/datasets/persistent",
        json={"name": "Aerial Views", "description": "Drone imagery"},
    )
    assert create_resp.status_code == 201
    ds_id = create_resp.get_json()["id"]

    list_resp = client.get("/api/v2/datasets/persistent")
    assert list_resp.status_code == 200
    assert len(list_resp.get_json()["datasets"]) == 1

    coco_resp = client.get(f"/api/v2/datasets/persistent/{ds_id}/export/coco")
    assert coco_resp.status_code == 200
    assert coco_resp.get_json()["info"]["description"] == "Aerial Views"
