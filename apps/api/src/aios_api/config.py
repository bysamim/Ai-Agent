"""Typed API configuration."""

from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class ApiSettings(BaseSettings):
    """Validated settings loaded at the API composition root."""

    model_config = SettingsConfigDict(
        env_prefix="AIOS_",
        case_sensitive=False,
        extra="forbid",
        frozen=True,
    )

    environment: Literal["local", "test", "production"] = "local"
    service_name: str = Field(default="aios-api", min_length=1, max_length=64)
    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    ollama_base_url: str = "http://127.0.0.1:11434"
    chat_model: str = "qwen3.5:4b"
    chat_model_digest: str = "2a654d98e6fba55d452b7043684e9b57a947e393bbffa62485a7aac05ee4eefd"
    chat_context_tokens: int = Field(default=8_192, ge=1, le=32_768)
    chat_max_output_tokens: int = Field(default=2_048, ge=1, le=8_192)

    @field_validator("api_host")
    @classmethod
    def validate_loopback_host(cls, value: str) -> str:
        """Reject network exposure in the local deployment profile."""
        if value not in {"127.0.0.1", "::1", "localhost"}:
            message = "api_host must be a loopback address"
            raise ValueError(message)
        return value

    @field_validator("service_name")
    @classmethod
    def normalize_service_name(cls, value: str) -> str:
        """Reject whitespace-only service names."""
        normalized = value.strip()
        if not normalized:
            message = "service_name must not be blank"
            raise ValueError(message)
        return normalized

    def safe_summary(self) -> dict[str, str | int]:
        """Return explicitly allowlisted diagnostic fields."""
        return {
            "environment": self.environment,
            "service_name": self.service_name,
            "api_host": self.api_host,
            "api_port": self.api_port,
            "log_level": self.log_level,
        }
