from __future__ import annotations

from flask import Flask, render_template

from app.auth.routes import auth_bp
from app.config import Config
from app.core.auth import init_auth
from app.core.db import init_app as init_db_app
from app.core.routes import core_bp
from app.tasks.routes import tasks_bp


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    init_db_app(app)
    init_auth(app)

    app.register_blueprint(core_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)

    @app.errorhandler(400)
    def bad_request(error):
        message = getattr(error, "description", "The request could not be processed.")
        return (
            render_template(
                "error.html",
                code=400,
                title="Bad request",
                message=message,
            ),
            400,
        )

    @app.errorhandler(404)
    def not_found(_error):
        return (
            render_template(
                "error.html",
                code=404,
                title="Page not found",
                message="The page you requested does not exist.",
            ),
            404,
        )

    return app
