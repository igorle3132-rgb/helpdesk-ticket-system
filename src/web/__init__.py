import os
from typing import Any

from flask import Flask, jsonify, render_template

from src.config import CONFIGURATIONS, PROJECT_ROOT
from src.services.ticket_manager import TicketManager
from src.storage.sqlite import SQLiteStorage


def create_app(
    manager: TicketManager | None = None,
    config: dict[str, Any] | None = None,
    environment: str | None = None,
) -> Flask:
    app = Flask(
        __name__,
        template_folder=str(PROJECT_ROOT / "templates"),
        static_folder=str(PROJECT_ROOT / "static"),
    )
    environment = environment or os.environ.get("APP_ENV", "development")
    config_class = CONFIGURATIONS.get(environment, CONFIGURATIONS["development"])
    app.config.from_object(config_class)
    if config:
        app.config.update(config)

    if environment == "production":
        app.config["DEBUG"] = False
        if not app.config.get("SECRET_KEY"):
            raise RuntimeError("SECRET_KEY is required in production.")

    if manager is None:
        manager = TicketManager(SQLiteStorage(app.config["DATABASE_PATH"]))
    app.extensions["ticket_manager"] = manager

    @app.get("/health")
    def health():
        return jsonify(status="ok"), 200

    from src.web.routes import web

    app.register_blueprint(web)

    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        app.logger.error("Unhandled server error: %s", error)
        return render_template("500.html"), 500

    return app
