"""Flask application for the ABROAD charging-station demo.

The package builds the app, registers the station route, and leaves SQL in
the sql/queries directory. No ORM is used.
"""

from pathlib import Path

from flask import Flask

ROOT = Path(__file__).resolve().parents[1]


def create_app() -> Flask:
    """Build the Flask app.

    Input: none.
    Output: a Flask instance with the station blueprint registered.
    """
    app = Flask(__name__, template_folder=str(ROOT / "templates"))
    app.config["SECRET_KEY"] = "dev-change-me"

    from app.stations import stations_bp

    # Register the only meeting route. The blueprint reads raw SQL from disk.
    app.register_blueprint(stations_bp)
    return app
