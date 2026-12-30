from functools import lru_cache
from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "English Journey"
    app_env: str = "development"
    app_secret_key: str = "development-only-change-before-deployment"
    database_url: str = "sqlite:///./data/database/english_journey.db"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_and_normalize(self) -> "Settings":
        if self.app_env.lower() not in {"development", "test"}:
            if self.app_secret_key == "development-only-change-before-deployment":
                raise ValueError("APP_SECRET_KEY must be changed outside development.")
            if len(self.app_secret_key) < 32:
                raise ValueError("APP_SECRET_KEY must contain at least 32 characters.")

        url = make_url(self.database_url)
        if url.get_backend_name() == "sqlite" and url.database:
            database = Path(url.database)
            if url.database != ":memory:" and not database.is_absolute():
                absolute_path = (PROJECT_ROOT / database).resolve()
                self.database_url = url.set(database=str(absolute_path)).render_as_string(
                    hide_password=False
                )

        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
