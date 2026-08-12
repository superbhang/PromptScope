"""
Application settings loaded from environment variables.

Uses pydantic-settings to validate and type-check every config value at
startup. A single cached ``get_settings()`` call is the canonical way to
access configuration throughout the codebase.
"""

from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralised application configuration.

    Values are read from environment variables (or a ``.env`` file located
    in the ``backend/`` directory).  Every variable listed here is required
    unless a default is provided.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────────────────
    app_name: str = "LLM Observatory"
    app_version: str = "1.0.0"
    environment: str = "development"
    log_level: str = "INFO"

    # ── Database ─────────────────────────────────────────────────────────
    database_url: str = (
        "postgresql+asyncpg://observatory:observatory@db:5432/llm_observatory"
    )
    database_url_sync: str = (
        "postgresql://observatory:observatory@db:5432/llm_observatory"
    )

    # ── LLM Provider API Keys ────────────────────────────────────────────
    gemini_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None

    # ── LiteLLM ──────────────────────────────────────────────────────────
    litellm_default_model: str = "gemini/gemini-2.5-flash"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached application settings singleton.

    The first call reads environment variables / ``.env``; subsequent calls
    return the same instance.
    """
    return Settings()
