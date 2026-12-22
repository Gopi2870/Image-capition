"""Application factory for the AI Image Caption Generator."""

from pathlib import Path
from flask import Flask


def create_app() -> Flask:
    """Create and configure the Flask application instance."""
    root_dir = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        template_folder=str(root_dir / "templates"),
        static_folder=str(root_dir / "static"),
    )

    from app.routes.main import main_bp

    app.register_blueprint(main_bp)
    return app
