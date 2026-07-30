"""Tests for bounded database readiness."""

import asyncio
import logging
from typing import Any, cast

import pytest
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncEngine

from aios_database.readiness import DatabaseReadinessProbe
from aios_observability.events import Event


class FakeConnection:
    """Async connection context with a controlled scalar."""

    def __init__(self, value: int = 1, error: Exception | None = None) -> None:
        self.value = value
        self.error = error

    async def __aenter__(self) -> "FakeConnection":
        if self.error is not None:
            raise self.error
        return self

    async def __aexit__(self, *_args: object) -> None:
        return None

    async def scalar(self, _statement: object) -> int:
        return self.value


class SlowConnection(FakeConnection):
    """Exceed the configured readiness deadline."""

    async def scalar(self, _statement: object) -> int:
        await asyncio.sleep(0.02)
        return 1


class FakeEngine:
    """Engine-shaped fake used without a network."""

    def __init__(self, connection: FakeConnection) -> None:
        self.connection = connection

    def connect(self) -> FakeConnection:
        return self.connection


def engine_with(connection: FakeConnection) -> AsyncEngine:
    """Cast an intentionally small protocol-compatible fake."""
    return cast(AsyncEngine, cast(Any, FakeEngine(connection)))


@pytest.mark.anyio
async def test_readiness_reports_available() -> None:
    result = await DatabaseReadinessProbe(engine_with(FakeConnection())).check()

    assert result.ready is True
    assert result.message == "available"


@pytest.mark.anyio
async def test_readiness_rejects_invalid_response() -> None:
    result = await DatabaseReadinessProbe(engine_with(FakeConnection(value=0))).check()

    assert result.ready is False
    assert result.message == "invalid response"


@pytest.mark.anyio
async def test_readiness_contains_driver_failure(
    caplog: pytest.LogCaptureFixture,
) -> None:
    error = OperationalError("SELECT 1", {}, RuntimeError("private"))
    caplog.set_level(logging.WARNING, logger="aios_database.readiness")
    result = await DatabaseReadinessProbe(engine_with(FakeConnection(error=error))).check()

    assert result.ready is False
    assert result.message == "unavailable"
    event = cast(Event, cast(Any, caplog.records[-1]).aios_event)
    assert event.name == "database.readiness.completed"
    assert event.outcome == "unavailable"
    assert event.details == {}
    assert "private" not in str(event)


@pytest.mark.anyio
async def test_readiness_contains_timeout() -> None:
    result = await DatabaseReadinessProbe(
        engine_with(SlowConnection()),
        timeout_seconds=0.001,
    ).check()

    assert result.ready is False
    assert result.message == "unavailable"


def test_readiness_requires_positive_timeout() -> None:
    with pytest.raises(ValueError, match="positive"):
        DatabaseReadinessProbe(engine_with(FakeConnection()), timeout_seconds=0)
