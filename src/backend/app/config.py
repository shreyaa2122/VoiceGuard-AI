"""Application settings, loaded from environment variables (see .env.example).

Design note: settings are built once via get_settings() (cached) instead of a
module-level global, so tests can override them by clearing the cache.
"""
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./data/voiceguard.db"

    # Optional. Empty string means "no key" -> deterministic-only mode.
    # repr=False keeps the secret out of accidental logging of the settings object.
    gemini_api_key: str = Field(default="", repr=False)
    gemini_model: str = "gemini-2.5-flash"
    ai_timeout_seconds: float = 10.0
    ai_enabled: bool = True

    app_env: str = "development"
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    load_sample_data: bool = True

    @property
    def ai_available(self) -> bool:
        """True only when AI is switched on AND a key exists. Never exposes the key."""
        return self.ai_enabled and bool(self.gemini_api_key.strip())

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
