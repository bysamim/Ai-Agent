"""Typed, secret-file-backed database configuration."""

from pathlib import Path
from typing import Any

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class DatabaseSettings(BaseSettings):
    """Validated local PostgreSQL settings without inline credentials."""

    model_config = SettingsConfigDict(
        env_prefix="AIOS_DATABASE_",
        case_sensitive=False,
        extra="forbid",
        frozen=True,
    )

    host: str = "127.0.0.1"
    port: int = Field(default=5432, ge=1, le=65535)
    name: str = Field(default="aios", min_length=1, max_length=63)
    username: str = Field(default="aios_app", min_length=1, max_length=63)
    password_file: Path = Path("storage/database/secrets/app_password")
    pool_size: int = Field(default=5, ge=1, le=10)
    max_overflow: int = Field(default=0, ge=0, le=5)
    pool_timeout_seconds: float = Field(default=5.0, gt=0, le=30)
    pool_recycle_seconds: int = Field(default=900, ge=60, le=3600)
    connect_timeout_seconds: int = Field(default=5, ge=1, le=30)
    statement_timeout_ms: int = Field(default=5000, ge=100, le=60000)

    @field_validator("host")
    @classmethod
    def validate_loopback_host(cls, value: str) -> str:
        """Keep the local deployment profile bound to loopback."""
        if value not in {"127.0.0.1", "::1", "localhost"}:
            message = "database host must be loopback"
            raise ValueError(message)
        return value

    @field_validator("name", "username")
    @classmethod
    def validate_identifier(cls, value: str) -> str:
        """Accept simple PostgreSQL identifiers only."""
        if not value.replace("_", "").isalnum() or value[0].isdigit():
            message = "database identifiers must contain letters, digits, or underscores"
            raise ValueError(message)
        return value

    def password(self) -> SecretStr:
        """Read and validate the owner-only password file."""
        path = self.password_file.expanduser()
        if not path.is_file():
            raise ValueError("database password file is missing")
        if path.stat().st_mode & 0o077:
            raise ValueError("database password file permissions must be 0600")
        value = path.read_text(encoding="utf-8").strip()
        if not value:
            raise ValueError("database password file is empty")
        return SecretStr(value)

    def url(self) -> URL:
        """Build a structured psycopg URL without string interpolation."""
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.username,
            password=self.password().get_secret_value(),
            host=self.host,
            port=self.port,
            database=self.name,
        )

    def safe_summary(self) -> dict[str, Any]:
        """Return allowlisted diagnostics without credentials or file paths."""
        return {
            "host": self.host,
            "port": self.port,
            "database": self.name,
            "username": self.username,
            "pool_size": self.pool_size,
            "max_overflow": self.max_overflow,
        }
