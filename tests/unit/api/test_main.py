"""Tests for API composition and process entry point."""

from typing import Any

from aios_api.config import ApiSettings
from aios_api.main import create_app, run


def test_create_app_retains_resolved_settings() -> None:
    settings = ApiSettings(environment="test", service_name="test-api")

    application = create_app(settings=settings)

    assert application.state.settings is settings


def test_run_passes_validated_settings_to_uvicorn(
    monkeypatch: Any,
) -> None:
    captured: dict[str, Any] = {}

    def fake_run(application: str, **kwargs: Any) -> None:
        captured["application"] = application
        captured.update(kwargs)

    monkeypatch.setattr("aios_api.main.uvicorn.run", fake_run)
    monkeypatch.setenv("AIOS_ENVIRONMENT", "test")
    monkeypatch.setenv("AIOS_API_PORT", "8123")

    run()

    assert captured == {
        "application": "aios_api.runtime:create_runtime_app",
        "host": "127.0.0.1",
        "port": 8123,
        "log_level": "info",
        "log_config": None,
        "access_log": False,
        "reload": False,
        "factory": True,
    }
