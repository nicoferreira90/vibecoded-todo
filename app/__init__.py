from __future__ import annotations

from flask import Flask, redirect, url_for

from app.blueprints.dashboard import bp as dashboard_bp
from app.blueprints.import_export import bp as import_export_bp
from app.blueprints.tasks import bp as tasks_bp
from app.db import close_db, init_db


def create_app() -> Flask:
    app = Flask(__name__)

    # Minimal config; can move to env vars later.
    app.config.setdefault("SECRET_KEY", "dev")
    app.config.setdefault("DATABASE_URL", "sqlite:///./app.db")

    init_db(app)
    app.teardown_appcontext(close_db)

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(import_export_bp)

    @app.get("/")
    def root():
        return redirect(url_for("dashboard.view"))

    return app


