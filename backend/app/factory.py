from __future__ import annotations

from flask import Flask
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from config import Config
from app.routes.analytics_routes import analytics_bp
from app.routes.auth_routes import auth_bp
from app.routes.candidate_routes import candidates_bp
from app.routes.interview_routes import interviews_bp
from app.routes.job_routes import jobs_bp
from app.routes.screening_routes import screening_bp
from app.routes.workflow_routes import workflows_bp
from app.utils.security import api_error


def create_app() -> Flask:
    Config.ensure_directories()
    flask_app = Flask(__name__)
    flask_app.config["SECRET_KEY"] = Config.SECRET_KEY
    flask_app.config["MAX_CONTENT_LENGTH"] = Config.MAX_CONTENT_LENGTH

    CORS(flask_app, resources={r"/api/*": {"origins": Config.CORS_ORIGINS}}, supports_credentials=True)

    Limiter(
        key_func=get_remote_address,
        app=flask_app,
        default_limits=[Config.RATE_LIMIT_DEFAULT],
        storage_uri="memory://",
    )

    flask_app.register_blueprint(auth_bp)
    flask_app.register_blueprint(jobs_bp)
    flask_app.register_blueprint(candidates_bp)
    flask_app.register_blueprint(screening_bp)
    flask_app.register_blueprint(workflows_bp)
    flask_app.register_blueprint(interviews_bp)
    flask_app.register_blueprint(analytics_bp)

    @flask_app.errorhandler(413)
    def file_too_large(_err):
        return api_error(f"Uploaded file exceeds the {Config.MAX_CONTENT_LENGTH_MB} MB size limit.", 413, "FILE_TOO_LARGE")

    @flask_app.errorhandler(404)
    def not_found(_err):
        return api_error("Endpoint not found.", 404, "NOT_FOUND")

    @flask_app.errorhandler(429)
    def rate_limited(_err):
        return api_error("Too many requests. Please slow down briefly.", 429, "RATE_LIMITED")

    @flask_app.errorhandler(500)
    def server_error(_err):
        return api_error("An unexpected internal server error occurred.", 500, "INTERNAL_ERROR")

    @flask_app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    return flask_app
