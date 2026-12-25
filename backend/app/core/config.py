
"""Application settings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Shiro API"
    environment: Literal["development", "test", "production"] = "development"

    cors_origins: str = "http://localhost:5173"

    # the app refuses to start without a database URL.
    database_url: str

    @field_validator("database_url")
    @classmethod
    def use_psycopg_driver(cls, value: str) -> str:
        """Hosts hand out postgres:// or postgresql:// URLs. SQLAlchemy needs to be
        told which driver to use, so rewrite both to postgresql+psycopg://."""
        if value.startswith("postgres://"):
            value = "postgresql://" + value.removeprefix("postgres://")
        if value.startswith("postgresql://"):
            value = "postgresql+psycopg://" + value.removeprefix("postgresql://")
        return value


    @property
    def cors_origin_list(self) -> list[str]:
        """Convert comma-separated origins into a list."""
        return [
            origin.strip().rstrip("/")
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    """Build settings once and reuse them."""
    return Settings()


settings = get_settings()
