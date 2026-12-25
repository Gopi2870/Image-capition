"""SQLAlchemy models for Team Workspaces, members, and activity logs."""

from datetime import datetime, timezone
from app.extensions import db


class TeamModel(db.Model):
    """Represents a collaborative team workspace."""

    __tablename__ = "teams"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False, unique=True)
    description = db.Column(db.Text, default="", nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    members = db.relationship(
        "TeamMemberModel", backref="team", lazy=True, cascade="all, delete-orphan"
    )
    activities = db.relationship(
        "TeamActivityModel", backref="team", lazy=True, cascade="all, delete-orphan"
    )


class TeamMemberModel(db.Model):
    """Represents a user membership and role within a team."""

    __tablename__ = "team_members"

    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False)
    username = db.Column(db.String(80), nullable=False)
    role = db.Column(db.String(32), default="editor", nullable=False)
    joined_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )


class TeamActivityModel(db.Model):
    """Audit log of actions performed within a team workspace."""

    __tablename__ = "team_activities"

    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False)
    actor = db.Column(db.String(80), nullable=False)
    action = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
