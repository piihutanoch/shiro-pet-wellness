"""Application settings.
Every setting is read from an environment variable with the same name
(case-insensitive). Locally, values can also come from backend/.env.
On a host such as Render, you type them into the dashboard instead.
"""
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ folder: this file is backend/app/core/config.py, so go up three levels.
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",  # works no matter which folder you start from
        env_file_encoding="utf-8",
        extra="ignore",  # unknown variables in .env are ignored, not errors
    )

    # --- Week 1 ---
    app_name: str = "Shiro API"
    environment: Literal["development", "test", "production"] = "development"
    # Comma-separated so it is easy to type into a hosting dashboard.
    cors_origins: str = "http://localhost:5173"

    # --- Week 2 ---
    # No default on purpose: the app refuses to start without a database URL.
    database_url: str

    # --- Week 3 ---
    # Signs login tokens. Anyone who knows it can forge a login, so it has no
    # default and must be at least 32 characters.
    secret_key: str = Field(min_length=32)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(default=60, gt=0)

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
        """'a, b/' -> ['a', 'b'] (spaces and trailing slashes removed)."""
        return [
            origin.strip().rstrip("/")
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    """Build Settings once and reuse it (reading .env on every call is wasteful)."""
    return Settings()


settings = get_settings()