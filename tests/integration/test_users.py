"""Integration tests for user auth, workspace, and export workflows."""

import json
from app.extensions import db
from app.services.export_service import generate_caption_report
from app.services.history_service import save_caption_history
from app.services.workspace_service import (
    compare_captions,
    get_caption_library,
    get_usage_statistics,
)


def test_user_registration_login_profile_and_preferences(app, client):
    with app.app_context():
        db.create_all()

    reg = client.post(
        "/auth/register",
        json={"username": "gopi", "email": "gopi@example.com", "password": "secret123"},
    )
    assert reg.status_code == 201

    login = client.post(
        "/auth/login",
        json={"email": "gopi@example.com", "password": "secret123"},
    )
    assert login.status_code == 200

    prof = client.put("/users/profile", json={"bio": "AI enthusiast"})
    assert prof.status_code == 200
    assert prof.get_json()["user"]["bio"] == "AI enthusiast"

    pref = client.put(
        "/users/preferences",
        json={"preferred_theme": "light", "preferred_tone": "witty"},
    )
    assert pref.status_code == 200
    assert pref.get_json()["preferred_theme"] == "light"

    dash = client.get("/users/dashboard")
    assert dash.status_code == 200
    assert "recent_captions" in dash.get_json()

    out = client.post("/auth/logout")
    assert out.status_code == 200


def test_workspace_library_stats_comparison_and_export(app):
    with app.app_context():
        db.create_all()
        e1 = save_caption_history("a.png", "a dog on grass", "#dog", "Animals")
        lib = get_caption_library()
        assert lib["total"] == 1

        stats = get_usage_statistics()
        assert stats["total_captions"] == 1
        assert stats["category_breakdown"]["Animals"] == 1

        cmp_res = compare_captions("a dog on grass", "a cat on grass")
        assert cmp_res["jaccard_similarity"] > 0

        report_json = json.loads(generate_caption_report([e1.to_dict()], "json"))
        assert report_json["count"] == 1
        report_csv = generate_caption_report([e1.to_dict()], "csv")
        assert "a dog on grass" in report_csv
