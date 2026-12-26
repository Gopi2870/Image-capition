"""Service layer for Team Workspaces, member roles, and activity logs."""

from typing import Any, Dict, List

from app.extensions import db
from app.models.team import TeamActivityModel, TeamMemberModel, TeamModel


class TeamService:
    """Manages collaborative team workspaces."""

    VALID_ROLES = {"owner", "editor", "viewer"}

    def create_team(self, name: str, owner_username: str, description: str = "") -> TeamModel:
        """Create a new team workspace and assign the creator as owner."""
        if TeamModel.query.filter_by(name=name.strip()).first():
            raise ValueError(f"Team '{name}' already exists.")
        team = TeamModel(name=name.strip(), description=description.strip())
        db.session.add(team)
        db.session.flush()
        db.session.add(
            TeamMemberModel(team_id=team.id, username=owner_username.strip(), role="owner")
        )
        db.session.add(
            TeamActivityModel(
                team_id=team.id,
                actor=owner_username.strip(),
                action=f"Created team '{team.name}'",
            )
        )
        db.session.commit()
        return team

    def add_member(
        self, team_id: int, username: str, role: str = "editor", actor: str = "system"
    ) -> TeamMemberModel:
        """Add a member to a team with a validated role."""
        if role not in self.VALID_ROLES:
            raise ValueError(f"Invalid role '{role}'. Must be one of {sorted(self.VALID_ROLES)}.")
        team = db.session.get(TeamModel, team_id)
        if not team:
            raise KeyError(f"Team {team_id} not found.")
        member = TeamMemberModel(team_id=team_id, username=username.strip(), role=role)
        db.session.add(member)
        db.session.add(
            TeamActivityModel(
                team_id=team_id,
                actor=actor,
                action=f"Added {username} as {role}",
            )
        )
        db.session.commit()
        return member

    def get_activity(self, team_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """Return recent activity log entries for a team."""
        team = db.session.get(TeamModel, team_id)
        if not team:
            raise KeyError(f"Team {team_id} not found.")
        rows = (
            TeamActivityModel.query.filter_by(team_id=team_id)
            .order_by(TeamActivityModel.id.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "id": r.id,
                "actor": r.actor,
                "action": r.action,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
