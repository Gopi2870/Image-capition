"""User authentication and workspace routes."""

from flask import Blueprint, jsonify, request, session
from app.exceptions import AppError, ValidationError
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


@users_bp.route("/auth/login", methods=["POST"])
def login():
    """Authenticate a user and start a session."""
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if user is None or not user.check_password(password):
        raise AppError("Invalid email or password.", status_code=401)

    session["user_id"] = user.id
    return jsonify({"user": user.to_dict()}), 200


@users_bp.route("/auth/logout", methods=["POST"])
def logout():
    """Clear the current user session."""
    session.pop("user_id", None)
    return jsonify({"message": "Logged out successfully."}), 200


def _get_current_user() -> User:
    user_id = session.get("user_id")
    if not user_id:
        raise AppError("Authentication required.", status_code=401)
    user = db.session.get(User, user_id)
    if user is None:
        raise AppError("User not found.", status_code=404)
    return user


@users_bp.route("/users/profile", methods=["GET", "PUT"])
def profile():
    """Get or update the authenticated user's profile."""
    user = _get_current_user()
    if request.method == "PUT":
        data = request.get_json(silent=True) or {}
        if "bio" in data:
            user.bio = str(data["bio"])[:300]
        db.session.commit()
    return jsonify({"user": user.to_dict()}), 200


@users_bp.route("/users/dashboard", methods=["GET"])
def dashboard():
    """Return personalized dashboard summary for the authenticated user."""
    from app.services.history_service import get_recent_history

    user = _get_current_user()
    recent = [entry.to_dict() for entry in get_recent_history(limit=10)]
    return jsonify({"user": user.to_dict(), "recent_captions": recent}), 200


@users_bp.route("/users/preferences", methods=["GET", "PUT"])
def preferences():
    """Get or update user theme and caption tone preferences."""
    user = _get_current_user()
    if request.method == "PUT":
        data = request.get_json(silent=True) or {}
        if "preferred_theme" in data:
            theme = str(data["preferred_theme"]).lower()
            if theme not in {"dark", "light"}:
                raise ValidationError("preferred_theme must be 'dark' or 'light'.")
            user.preferred_theme = theme
        if "preferred_tone" in data:
            user.preferred_tone = str(data["preferred_tone"]).lower()[:30]
        db.session.commit()
    return jsonify(
        {
            "preferred_theme": user.preferred_theme,
            "preferred_tone": user.preferred_tone,
        }
    ), 200
