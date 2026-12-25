"""Integration tests for Team Workspaces service and API v2."""

import pytest

from app.extensions import db
from app.services.team_service import TeamService


@pytest.fixture(autouse=True)
def _setup_db(app):
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


def test_team_service_and_activity(app):
    """TeamService should create teams, add members, and record activity logs."""
    with app.app_context():
        svc = TeamService()
        team = svc.create_team("Design Ops", "alice", "Brand imagery")
        assert team.id is not None

        member = svc.add_member(team.id, "bob", role="editor", actor="alice")
        assert member.role == "editor"

        activity = svc.get_activity(team.id)
        assert len(activity) == 2

        with pytest.raises(ValueError):
            svc.add_member(team.id, "charlie", role="admin")
