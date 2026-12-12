from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-backed application settings."""

    openai_api_key: str | None = None
    llm_model: str = "gpt-4o-mini"
    ai_engine_secret: str = "local-development-secret-change-me"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache

def get_settings() -> Settings:
    return Settings()
