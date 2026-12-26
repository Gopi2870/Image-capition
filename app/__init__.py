"""Application factory for the AI Image Caption Generator."""

from pathlib import Path
from typing import Any, Optional
from flask import Flask
from app.config import get_config


def create_app(config_name: Optional[str] = None, config_object: Any = None) -> Flask:
    """Create and configure the Flask application instance."""
    root_dir = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        template_folder=str(root_dir / "templates"),
        static_folder=str(root_dir / "static"),
    )

    if config_object is not None:
        app.config.from_object(config_object)
    else:
        app.config.from_object(get_config(config_name))

    from app.extensions import db, migrate
    from app.logging_config import setup_logging
    from app.exceptions import register_error_handlers

    db.init_app(app)
    migrate.init_app(app, db)
    setup_logging(app)
    register_error_handlers(app)

    from app.routes.main import main_bp
    from app.routes.health import health_bp
    from app.routes.users import users_bp
    from app.routes.images import images_bp
    from app.routes.api import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(images_bp)
    app.register_blueprint(api_bp)
    from app.routes.api_v2 import api_v2_bp
    app.register_blueprint(api_v2_bp)
    return app
