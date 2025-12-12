from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="", extra="ignore")

    app_name: str = Field(default="phone-address-service")
    version: str = Field(default="1.0.0")
    api_prefix: str = Field(default="/api/v1")

    redis_url: str = Field(default="redis://redis:6379/0")
    log_level: str = Field(default="INFO")  # DEBUG/INFO/WARNING/ERROR


@lru_cache
def get_settings() -> Settings:
    return Settings()
