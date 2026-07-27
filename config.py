import os
from pathlib import Path

from dotenv import load_dotenv


# Base directory of the application
BASE_DIR = Path(__file__).resolve().parent


# Load environment variables from .env if present
env_file = BASE_DIR / ".env"

if env_file.exists():
    load_dotenv(dotenv_path=env_file)
else:
    load_dotenv(dotenv_path=BASE_DIR / ".env.example")


class Config:
    """Base configuration class."""

    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "default-finverse-3d-secret-key-2026",
    )

    DATABASE_PATH = Path(
        os.getenv(
            "DATABASE_PATH",
            BASE_DIR / "database" / "finance.db",
        )
    )

    if not DATABASE_PATH.is_absolute():
        DATABASE_PATH = BASE_DIR / DATABASE_PATH

    BACKUP_DIRECTORY = Path(
        os.getenv(
            "BACKUP_DIRECTORY",
            BASE_DIR / "backups",
        )
    )

    if not BACKUP_DIRECTORY.is_absolute():
        BACKUP_DIRECTORY = BASE_DIR / BACKUP_DIRECTORY

    DEFAULT_CURRENCY = os.getenv(
        "DEFAULT_CURRENCY",
        "INR",
    )

    CURRENCY_SYMBOL = "₹"

    # Google OAuth configuration
    GOOGLE_CLIENT_ID = os.getenv(
        "GOOGLE_CLIENT_ID",
        "",
    )

    GOOGLE_CLIENT_SECRET = os.getenv(
        "GOOGLE_CLIENT_SECRET",
        "",
    )

    GOOGLE_REDIRECT_URI = os.getenv(
        "GOOGLE_REDIRECT_URI",
        "http://127.0.0.1:5000/auth/google/callback",
    )

    # Cookie and session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False

    MAX_CONTENT_LENGTH = int(
        os.getenv(
            "MAX_CONTENT_LENGTH",
            16 * 1024 * 1024,
        )
    )

    # Flask-WTF CSRF
    WTF_CSRF_ENABLED = True
    WTF_CSRF_SECRET_KEY = SECRET_KEY


class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG = os.getenv(
        "FLASK_DEBUG",
        "true",
    ).lower() in ("true", "1", "t")

    TESTING = False


class TestingConfig(Config):
    """Testing configuration with isolated database."""

    TESTING = True
    DEBUG = False
    WTF_CSRF_ENABLED = False

    DATABASE_PATH = (
        BASE_DIR
        / "tests"
        / "test_finance.db"
    )