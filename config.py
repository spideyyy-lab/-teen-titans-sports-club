import os
import secrets
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
os.makedirs(INSTANCE_DIR, exist_ok=True)

# Load .env file for local development if present
load_dotenv(os.path.join(BASE_DIR, ".env"))


def _is_production():
    """Detect whether the application is running in a production environment."""
    return (
        os.environ.get("FLASK_ENV", "").lower() == "production"
        or os.environ.get("RENDER", "").lower() == "true"
        or bool(os.environ.get("RENDER_EXTERNAL_HOSTNAME"))
    )


def _get_secret_key():
    """Load SECRET_KEY from environment, or generate/persist a local dev key."""
    env_key = os.environ.get("SECRET_KEY", "").strip()
    if env_key:
        return env_key

    if _is_production():
        raise RuntimeError(
            "SECRET_KEY environment variable is required in production."
        )

    dev_secret_file = os.path.join(INSTANCE_DIR, ".dev_secret")
    if os.path.exists(dev_secret_file):
        with open(dev_secret_file, "r", encoding="utf-8") as fh:
            saved_key = fh.read().strip()
            if saved_key:
                return saved_key

    generated = secrets.token_hex(32)
    with open(dev_secret_file, "w", encoding="utf-8") as fh:
        fh.write(generated)
    return generated


def _get_database_uri():
    """Return PostgreSQL URI in production or local SQLite URI in development."""
    db_url = os.environ.get("DATABASE_URL", "").strip()
    if db_url:
        if db_url.startswith("postgres://"):
            db_url = db_url.replace("postgres://", "postgresql+psycopg://", 1)
        elif db_url.startswith("postgresql://"):
            db_url = db_url.replace("postgresql://", "postgresql+psycopg://", 1)
        return db_url

    sqlite_path = os.path.join(INSTANCE_DIR, "teen_titans.db")
    return f"sqlite:///{sqlite_path}"


class Config:
    """Application configuration for local development and production deployment."""

    SECRET_KEY = _get_secret_key()
    SQLALCHEMY_DATABASE_URI = _get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }

    # Security & session cookies
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _is_production()
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    # CSRF protection
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    # File upload constraints (2 MB max)
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "images", "sports")
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

    # Club metadata & editable sample contact information
    CLUB_NAME = "TEEN TITANS SPORTS CLUB"
    CLUB_SHORT_NAME = "TEEN TITANS"
    CLUB_TAGLINE = "Unleash Your Inner Champion"
    CLUB_EMAIL = os.environ.get("CLUB_EMAIL", "sportsclub@college-sample.edu")
    CLUB_PHONE = os.environ.get("CLUB_PHONE", "+91 98765 43210 (Sample)")
    CLUB_ADDRESS = os.environ.get(
        "CLUB_ADDRESS",
        "Sports Complex, Sample College Campus, Academic Road, City - 600001 (Update with your college address)",
    )
