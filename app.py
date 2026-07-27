import os

from flask import Flask, render_template

from config import DevelopmentConfig
from database.database import close_db, init_db
from extensions import csrf, oauth

# Import Blueprints
from routes.auth_routes import auth_bp
from routes.budget_routes import budget_bp
from routes.dashboard_routes import dashboard_bp
from routes.report_routes import report_bp
from routes.transaction_routes import transaction_bp


def create_app(config_class=DevelopmentConfig):
    """Create and configure the FinVerse Flask application."""

    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize Flask extensions.
    csrf.init_app(app)
    oauth.init_app(app)

    # Register Google as an OpenID Connect provider.
    oauth.register(
        name="google",
        client_id=app.config.get("GOOGLE_CLIENT_ID"),
        client_secret=app.config.get("GOOGLE_CLIENT_SECRET"),
        server_metadata_url=(
            "https://accounts.google.com/.well-known/"
            "openid-configuration"
        ),
        client_kwargs={
            "scope": "openid profile email"
        },
    )

    # Close database connections after each request.
    app.teardown_appcontext(close_db)

    # Register Blueprints.
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(transaction_bp)
    app.register_blueprint(budget_bp)
    app.register_blueprint(report_bp)

    @app.route("/")
    def index():
        """Render the public landing page."""
        return render_template("index.html")

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        return render_template("500.html"), 500

    # Create SQLite tables when the app starts.
    with app.app_context():
        init_db()

    return app


app = create_app()


if __name__ == "__main__":
    debug_mode = os.getenv(
        "FLASK_DEBUG",
        "true",
    ).lower() in ("true", "1", "t")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=debug_mode,
    )