"""User authentication and workspace routes."""

from flask import Blueprint, jsonify, request
from app.exceptions import ValidationError
from app.extensions import db
from app.models.user import User

users_bp = Blueprint("users", __name__)


@users_bp.route("/auth/register", methods=["POST"])
def register():
    """Register a new user account."""
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not username or not email or len(password) < 6:
        raise ValidationError("Username, email, and password (min 6 chars) are required.")

    if User.query.filter(db.or_(User.username == username, User.email == email)).first():
        raise ValidationError("Username or email already exists.")

    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify({"user": user.to_dict()}), 201
