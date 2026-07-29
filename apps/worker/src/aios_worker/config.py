"""Typed worker configuration."""

from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class WorkerSettings(BaseSettings):
    """Immutable settings loaded at the worker composition root."""

    model_config = SettingsConfigDict(
        env_prefix="AIOS_",
        case_sensitive=False,
        extra="forbid",
        frozen=True,
    )

    environment: Literal["local", "test", "production"] = "local"
    worker_name: str = Field(default="aios-worker", min_length=1, max_length=64)
    worker_component_stop_timeout_seconds: float = Field(
        default=5.0,
        gt=0,
        le=60,
    )
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @field_validator("worker_name")
    @classmethod
    def normalize_worker_name(cls, value: str) -> str:
        """Reject whitespace-only worker names."""
        normalized = value.strip()
        if not normalized:
            message = "worker_name must not be blank"
            raise ValueError(message)
        return normalized

    def safe_summary(self) -> dict[str, str | float]:
        """Return allowlisted non-secret diagnostic settings."""
        return {
            "environment": self.environment,
            "worker_name": self.worker_name,
            "worker_component_stop_timeout_seconds": (self.worker_component_stop_timeout_seconds),
            "log_level": self.log_level,
        }
