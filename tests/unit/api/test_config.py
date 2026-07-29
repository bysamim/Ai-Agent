"""Tests for typed API settings."""

import pytest
from pydantic import ValidationError

from aios_api.config import ApiSettings


def test_settings_have_loopback_safe_defaults() -> None:
    settings = ApiSettings()

    assert settings.safe_summary() == {
        "environment": "local",
        "service_name": "aios-api",
        "api_host": "127.0.0.1",
        "api_port": 8000,
        "log_level": "INFO",
    }


def test_settings_load_prefixed_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AIOS_ENVIRONMENT", "test")
    monkeypatch.setenv("AIOS_SERVICE_NAME", "  test-api  ")
    monkeypatch.setenv("AIOS_API_HOST", "::1")
    monkeypatch.setenv("AIOS_API_PORT", "8123")
    monkeypatch.setenv("AIOS_LOG_LEVEL", "DEBUG")

    settings = ApiSettings()

    assert settings.environment == "test"
    assert settings.service_name == "test-api"
    assert settings.api_host == "::1"
    assert settings.api_port == 8123
    assert settings.log_level == "DEBUG"


@pytest.mark.parametrize("host", ["0.0.0.0", "::", "192.168.1.4"])
def test_settings_reject_non_loopback_hosts(host: str) -> None:
    with pytest.raises(ValidationError, match="loopback"):
        ApiSettings(api_host=host)


def test_settings_reject_blank_service_name() -> None:
    with pytest.raises(ValidationError, match="must not be blank"):
        ApiSettings(service_name=" ")


def test_settings_reject_invalid_port() -> None:
    with pytest.raises(ValidationError):
        ApiSettings(api_port=0)


def test_settings_are_immutable() -> None:
    settings = ApiSettings()

    with pytest.raises(ValidationError, match="frozen"):
        settings.api_port = 9000
