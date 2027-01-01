"""Environment-driven application configuration for LaunchPath backend."""

from functools import lru_cache
from typing import List

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "LaunchPath API"
    app_env: str = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    # Database
    database_url: str = Field(
        ...,
        description="SQLAlchemy database URL (PostgreSQL in production/dev).",
    )

    # JWT Authentication
    jwt_secret_key: str = Field(
        ...,
        min_length=16,
        description="Secret key used to sign JWT access tokens.",
    )
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 120

    # CORS
    cors_origins: str = "http://localhost:8501,http://127.0.0.1:8501"

    # LLM configuration (provider-agnostic; used in later phases)
    llm_provider: str = "mock"
    llm_api_key: str = ""
    llm_model: str = ""

    @field_validator("jwt_access_token_expire_minutes")
    @classmethod
    def validate_token_expiry(cls, value: int) -> int:
        if value < 5 or value > 43200:
            raise ValueError("JWT_ACCESS_TOKEN_EXPIRE_MINUTES must be between 5 and 43200.")
        return value

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        if self.app_env.lower() == "production":
            if "replace_with" in self.jwt_secret_key.lower() or len(self.jwt_secret_key) < 32:
                raise ValueError(
                    "Production JWT_SECRET_KEY must be a strong random string of at least 32 characters."
                )
            if self.debug:
                raise ValueError("DEBUG must be False in production.")
        return self

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
