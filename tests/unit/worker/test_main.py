"""Tests for worker process composition."""

import asyncio
from typing import Any

import pytest

from aios_worker.config import WorkerSettings
from aios_worker.lifecycle import WorkerState
from aios_worker.main import run, serve
from aios_worker.shutdown import ShutdownSignal


class FakeLoop:
    """Signal-registration recorder."""

    def __init__(self, *, unsupported: bool = False) -> None:
        self.unsupported = unsupported
        self.added: list[Any] = []
        self.removed: list[Any] = []

    def add_signal_handler(self, process_signal: Any, callback: Any, *args: Any) -> None:
        if self.unsupported:
            raise NotImplementedError
        self.added.append((process_signal, callback, args))

    def remove_signal_handler(self, process_signal: Any) -> bool:
        self.removed.append(process_signal)
        return True


def test_serve_installs_and_removes_process_signals(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_loop = FakeLoop()
    shutdown = ShutdownSignal()
    shutdown.request("test_complete")
    monkeypatch.setattr("aios_worker.main.asyncio.get_running_loop", lambda: fake_loop)

    runtime = asyncio.run(
        serve(
            settings=WorkerSettings(environment="test"),
            shutdown_signal=shutdown,
        )
    )

    assert runtime.lifecycle.state is WorkerState.STOPPED
    assert len(fake_loop.added) == 2
    assert len(fake_loop.removed) == 2


def test_serve_tolerates_unsupported_signal_handlers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_loop = FakeLoop(unsupported=True)
    shutdown = ShutdownSignal()
    shutdown.request("test_complete")
    monkeypatch.setattr("aios_worker.main.asyncio.get_running_loop", lambda: fake_loop)

    runtime = asyncio.run(
        serve(
            settings=WorkerSettings(environment="test"),
            shutdown_signal=shutdown,
        )
    )

    assert runtime.lifecycle.state is WorkerState.STOPPED
    assert fake_loop.removed == []


def test_process_entry_point_uses_validated_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    observed: dict[str, Any] = {}

    async def fake_serve(*, settings: WorkerSettings) -> None:
        observed["settings"] = settings

    monkeypatch.setattr("aios_worker.main.serve", fake_serve)
    monkeypatch.setenv("AIOS_ENVIRONMENT", "test")
    monkeypatch.setenv("AIOS_WORKER_NAME", "entry-worker")

    run()

    settings = observed["settings"]
    assert isinstance(settings, WorkerSettings)
    assert settings.worker_name == "entry-worker"
