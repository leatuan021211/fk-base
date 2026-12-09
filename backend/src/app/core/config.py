"""Typed settings loaded from the environment (prefix APP_) or a .env file."""

from enum import StrEnum
from functools import lru_cache
from typing import Final

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.i18n import Language

ASYNC_DRIVER_SCHEME: Final = "postgresql+asyncpg://"


class Environment(StrEnum):
    LOCAL = "local"
    TEST = "test"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env", extra="ignore")

    name: str = "fkskills-api"
    environment: Environment = Environment.LOCAL
    log_level: str = "INFO"
    default_language: Language = Language.EN
    error_type_base_url: str = "https://errors.fkskills-api.local"

    database_url: str
    db_pool_size: int = Field(default=5, ge=1)
    db_max_overflow: int = Field(default=10, ge=0)
    db_pool_timeout_seconds: float = Field(default=10.0, gt=0)
    db_connect_timeout_seconds: float = Field(default=5.0, gt=0)
    db_statement_timeout_ms: int = Field(default=30_000, gt=0)
    db_echo: bool = False

    @field_validator("database_url")
    @classmethod
    def _require_async_driver(cls, value: str) -> str:
        if not value.startswith(ASYNC_DRIVER_SCHEME):
            message = f"database_url must start with {ASYNC_DRIVER_SCHEME}"
            raise ValueError(message)
        return value

    @property
    def docs_enabled(self) -> bool:
        return self.environment is not Environment.PRODUCTION

    @property
    def json_logs(self) -> bool:
        """Production writes JSON lines for the log collector; elsewhere plain text."""
        return self.environment is Environment.PRODUCTION

    @property
    def hsts_enabled(self) -> bool:
        """HSTS only where the site is served over HTTPS for good."""
        return self.environment is Environment.PRODUCTION


@lru_cache
def get_settings() -> Settings:
    return Settings()  # values come from the environment
