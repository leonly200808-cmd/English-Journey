from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import PROJECT_ROOT, Settings


def test_relative_sqlite_path_is_resolved_from_project_root() -> None:
    settings = Settings(
        _env_file=None,
        database_url="sqlite:///./data/database/test.db",
    )

    expected = (PROJECT_ROOT / "data/database/test.db").resolve()
    assert settings.database_url == f"sqlite:///{expected}"


def test_production_rejects_development_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            app_env="production",
            app_secret_key="development-only-change-before-deployment",
        )


def test_production_requires_long_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            app_env="production",
            app_secret_key="too-short",
        )


def test_absolute_sqlite_path_is_preserved() -> None:
    database_path = Path("/tmp/english-journey-test.db")
    settings = Settings(
        _env_file=None,
        database_url=f"sqlite:///{database_path}",
    )

    assert settings.database_url == f"sqlite:///{database_path}"
