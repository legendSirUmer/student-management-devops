import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app(test_config=None):
    """Application factory for the Student Management System."""
    app = Flask(__name__)

    default_db_url = os.environ.get("DATABASE_URL", "sqlite:///students.db")
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key-change-in-prod"),
        SQLALCHEMY_DATABASE_URI=default_db_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        APP_VERSION=os.environ.get("APP_VERSION", "v1.0.0"),
        APP_ENVIRONMENT=os.environ.get("APP_ENVIRONMENT", "development"),
    )

    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)

    from app.routes import bp as main_bp
    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()

    return app
