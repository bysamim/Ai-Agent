"""Tests for framework-independent readiness evaluation."""

import asyncio

from aios_api.application.health import HealthService, ReadinessResult


class StubCheck:
    """Controllable readiness check."""

    def __init__(self, *, name: str, ready: bool) -> None:
        self._name = name
        self._ready = ready

    @property
    def name(self) -> str:
        return self._name

    async def check(self) -> ReadinessResult:
        return ReadinessResult(
            name=self.name,
            ready=self._ready,
            message="available" if self._ready else "unavailable",
        )


class FailingCheck:
    """Adapter that fails unexpectedly."""

    @property
    def name(self) -> str:
        return "failing"

    async def check(self) -> ReadinessResult:
        raise RuntimeError("private adapter detail")


def test_no_dependencies_are_ready() -> None:
    report = asyncio.run(HealthService().readiness())

    assert report.ready is True
    assert report.checks == ()


def test_all_dependencies_must_be_ready() -> None:
    service = HealthService(
        (
            StubCheck(name="database", ready=True),
            StubCheck(name="storage", ready=False),
        )
    )

    report = asyncio.run(service.readiness())

    assert report.ready is False
    assert [result.name for result in report.checks] == ["database", "storage"]


def test_unexpected_check_failure_is_contained() -> None:
    report = asyncio.run(HealthService((FailingCheck(),)).readiness())

    assert report.ready is False
    assert report.checks == (ReadinessResult(name="failing", ready=False, message="check failed"),)
