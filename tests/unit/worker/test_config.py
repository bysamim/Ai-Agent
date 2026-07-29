"""Tests for typed worker settings."""

import pytest
from pydantic import ValidationError

from aios_worker.config import WorkerSettings


def test_worker_settings_have_safe_defaults() -> None:
    settings = WorkerSettings()

    assert settings.safe_summary() == {
        "environment": "local",
        "worker_name": "aios-worker",
        "worker_component_stop_timeout_seconds": 5.0,
        "log_level": "INFO",
    }


def test_worker_settings_load_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AIOS_ENVIRONMENT", "test")
    monkeypatch.setenv("AIOS_WORKER_NAME", " test-worker ")
    monkeypatch.setenv("AIOS_WORKER_COMPONENT_STOP_TIMEOUT_SECONDS", "0.5")
    monkeypatch.setenv("AIOS_LOG_LEVEL", "DEBUG")

    settings = WorkerSettings()

    assert settings.environment == "test"
    assert settings.worker_name == "test-worker"
    assert settings.worker_component_stop_timeout_seconds == 0.5
    assert settings.log_level == "DEBUG"


def test_worker_settings_reject_blank_name() -> None:
    with pytest.raises(ValidationError, match="must not be blank"):
        WorkerSettings(worker_name=" ")


@pytest.mark.parametrize("timeout", [0, 61])
def test_worker_settings_reject_unsafe_stop_timeout(timeout: float) -> None:
    with pytest.raises(ValidationError):
        WorkerSettings(worker_component_stop_timeout_seconds=timeout)


def test_worker_settings_are_immutable() -> None:
    settings = WorkerSettings()

    with pytest.raises(ValidationError, match="frozen"):
        settings.worker_name = "changed"
