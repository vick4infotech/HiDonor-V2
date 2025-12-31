from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AnyHttpUrl, field_validator
from typing import List


class Settings(BaseSettings):
    """Environment-based configuration.

    - Never import this module at import-time in places that may be executed by tooling
      that doesn't load env (e.g., alembic), unless you guard it.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    APP_NAME: str = "HiDonor"
    ENV: str = "dev"  # dev|staging|prod
    DEBUG: bool = False
    CORS_ORIGINS: str = "http://localhost:3000"

    # Database
    DATABASE_URL: str

    # Security
    JWT_SECRET: str
    JWT_ACCESS_TTL_MINUTES: int = 15
    JWT_REFRESH_TTL_DAYS: int = 14

    # Password hashing
    # bcrypt cost factor (work factor). 12 is a common baseline for modern CPUs.
    # Make this configurable so deployments can tune it up/down.
    BCRYPT_ROUNDS: int = 12

    # Redis / rate limiting
    REDIS_URL: str
    RATE_LIMIT_REQUESTS: int = 60
    RATE_LIMIT_WINDOW_SECONDS: int = 60

    # LLM / OpenRouter
    OPENROUTER_API_KEY: str | None = None
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENROUTER_DEFAULT_MODEL: str = "anthropic/claude-3.5-sonnet"
    MOCK_LLM: bool = False

    # Jobs
    USE_RQ: bool = False  # optional redis-backed background jobs

    @field_validator("CORS_ORIGINS")
    @classmethod
    def _cors_to_list(cls, v: str) -> str:
        # Keep as comma-separated string for simplicity; split in app factory.
        return v

    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()
