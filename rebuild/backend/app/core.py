from __future__ import annotations

import os
from pathlib import Path

APP_ENV = os.getenv("APP_ENV", "development")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/english_journey.db")
SESSION_TTL_HOURS = int(os.getenv("SESSION_TTL_HOURS", "168"))
INITIAL_ADMIN_USERNAME = os.getenv("INITIAL_ADMIN_USERNAME", "Leon")
INITIAL_ADMIN_PASSWORD = os.getenv("INITIAL_ADMIN_PASSWORD", "")


def ensure_sqlite_parent() -> None:
    prefix = "sqlite:///"
    if DATABASE_URL.startswith(prefix) and DATABASE_URL != "sqlite:///:memory:":
        path = Path(DATABASE_URL[len(prefix):])
        if not path.is_absolute():
            path = Path.cwd() / path
        path.parent.mkdir(parents=True, exist_ok=True)
