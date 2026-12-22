"""Custom application exceptions and global Flask error handlers."""

from flask import Flask, jsonify


class AppError(Exception):
    """Base application exception."""

    status_code = 500

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code


class ValidationError(AppError):
    """Raised when user input or uploaded files fail validation."""

    status_code = 400


class ModelInferenceError(AppError):
    """Raised when AI model loading or inference fails."""

    status_code = 500


def register_error_handlers(app: Flask) -> None:
    """Register global error handlers on the Flask app."""

    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        app.logger.warning("Application error (%s): %s", error.status_code, error.message)
        return jsonify({"error": error.message}), error.status_code

    @app.errorhandler(413)
    def handle_file_too_large(_error):
        return jsonify({"error": "Uploaded file exceeds maximum allowed size."}), 413

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(500)
    def handle_internal_error(error):
        app.logger.exception("Unhandled internal error: %s", error)
        return jsonify({"error": "An unexpected internal error occurred."}), 500
