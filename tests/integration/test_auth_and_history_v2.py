"""Integration tests for REST API v2 auth, profile, history, and favorites."""

import pytest

from app.extensions import db
from app.repositories.caption_repository import CaptionRepository


@pytest.fixture(autouse=True)
def _setup_db(app):
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


def test_api_v2_auth_flow(client):
    """Register, login, and profile endpoints should work end-to-end."""
    reg = client.post(
        "/api/v2/auth/register",
        json={"username": "dana", "email": "dana@example.com", "password": "password123"},
    )
    assert reg.status_code == 201

    login = client.post(
        "/api/v2/auth/login",
        json={"username": "dana", "password": "password123"},
    )
    assert login.status_code == 200
    assert login.get_json()["username"] == "dana"

    prof = client.get("/api/v2/auth/profile/dana")
    assert prof.status_code == 200
    assert prof.get_json()["email"] == "dana@example.com"


def test_api_v2_history_and_favorites(app, client):
    """History listing, search, and favorite toggling should work."""
    with app.app_context():
        repo = CaptionRepository()
        item = repo.create(
            image_filename="mountain.jpg",
            caption="Snowy mountain peak",
            is_favorite=False,
        )
        item_id = item.id

    resp = client.get("/api/v2/history?q=Snowy")
    assert resp.status_code == 200
    assert len(resp.get_json()["items"]) == 1

    fav = client.post(f"/api/v2/history/{item_id}/favorite")
    assert fav.status_code == 200
    assert fav.get_json()["is_favorite"] is True

    fav_list = client.get("/api/v2/history?favorites=true")
    assert fav_list.status_code == 200
    assert len(fav_list.get_json()["items"]) == 1
