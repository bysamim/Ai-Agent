"""Tests for cooperative shutdown requests."""

import asyncio

import pytest

from aios_worker.shutdown import ShutdownSignal


def test_first_shutdown_reason_wins() -> None:
    shutdown = ShutdownSignal()

    assert shutdown.request("sigterm") is True
    assert shutdown.request("later") is False
    assert shutdown.requested is True
    assert shutdown.reason == "sigterm"
    assert asyncio.run(shutdown.wait()) == "sigterm"


def test_wait_rejects_impossible_missing_reason_state() -> None:
    shutdown = ShutdownSignal()
    shutdown._event.set()

    with pytest.raises(RuntimeError, match="without a reason"):
        asyncio.run(shutdown.wait())
