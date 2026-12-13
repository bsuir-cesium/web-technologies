import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

STORAGE_DIR = BASE_DIR / "storage"
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

STORAGE_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)
TEMPLATES_DIR.mkdir(exist_ok=True)


def _required_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Environment variable {name!r} is required")
    return value


MYSQL_HOST = os.environ.get("MYSQL_HOST", "database")
MYSQL_PORT = int(os.environ.get("MYSQL_PORT", "3306"))
MYSQL_USER = _required_env("MYSQL_USER")
MYSQL_PASSWORD = _required_env("MYSQL_PASSWORD")
MYSQL_DATABASE = _required_env("MYSQL_DATABASE")

JWT_SECRET = _required_env("JWT_SECRET")
JWT_ALGORITHM = "HS256"

COOKIE_NAME = "session"
REMEMBER_MAX_AGE = 24 * 3600
