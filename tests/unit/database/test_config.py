"""Tests for secret-safe database configuration."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from aios_database.config import DatabaseSettings


def password_file(tmp_path: Path, value: str = "test-secret") -> Path:
    """Create an owner-only password file."""
    path = tmp_path / "password"
    path.write_text(value, encoding="utf-8")
    path.chmod(0o600)
    return path


def test_settings_build_structured_url_and_safe_summary(tmp_path: Path) -> None:
    secret_path = password_file(tmp_path, "contains:@/special")
    settings = DatabaseSettings(password_file=secret_path)

    url = settings.url()

    assert url.drivername == "postgresql+psycopg"
    assert url.password == "contains:@/special"
    assert "contains" not in str(url)
    assert settings.safe_summary() == {
        "host": "127.0.0.1",
        "port": 5432,
        "database": "aios",
        "username": "aios_app",
        "pool_size": 5,
        "max_overflow": 0,
    }


@pytest.mark.parametrize("mode", [0o644, 0o640, 0o604])
def test_password_rejects_unsafe_permissions(tmp_path: Path, mode: int) -> None:
    secret_path = password_file(tmp_path)
    secret_path.chmod(mode)

    with pytest.raises(ValueError, match="permissions"):
        DatabaseSettings(password_file=secret_path).password()


def test_password_rejects_missing_and_empty_files(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="missing"):
        DatabaseSettings(password_file=tmp_path / "missing").password()

    empty = password_file(tmp_path, " \n")
    with pytest.raises(ValueError, match="empty"):
        DatabaseSettings(password_file=empty).password()


@pytest.mark.parametrize("host", ["0.0.0.0", "database", "192.168.1.2"])
def test_settings_reject_non_loopback_hosts(host: str) -> None:
    with pytest.raises(ValidationError, match="loopback"):
        DatabaseSettings(host=host)


def test_settings_reject_invalid_database_name() -> None:
    with pytest.raises(ValidationError, match="identifiers"):
        DatabaseSettings(name="invalid-name")


def test_settings_reject_invalid_username() -> None:
    with pytest.raises(ValidationError, match="identifiers"):
        DatabaseSettings(username="invalid-name")
