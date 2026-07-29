"""Integration tests for worker component lifecycle coordination."""

import asyncio
from collections.abc import Coroutine
from typing import Any

import pytest

from aios_worker.config import WorkerSettings
from aios_worker.context import WorkerContext
from aios_worker.lifecycle import WorkerState
from aios_worker.runtime import WorkerCleanupError, WorkerRuntime
from aios_worker.shutdown import ShutdownSignal


class RecordingComponent:
    """Controllable component that records lifecycle events."""

    def __init__(
        self,
        name: str,
        events: list[str],
        *,
        fail_start: bool = False,
        fail_stop: bool = False,
        stop_delay: float = 0,
    ) -> None:
        self._name = name
        self._events = events
        self._fail_start = fail_start
        self._fail_stop = fail_stop
        self._stop_delay = stop_delay

    @property
    def name(self) -> str:
        return self._name

    async def start(self, context: WorkerContext) -> None:
        self._events.append(f"start:{self.name}:{context.service}")
        if self._fail_start:
            raise RuntimeError("private startup failure")

    async def stop(self) -> None:
        self._events.append(f"stop:{self.name}")
        if self._stop_delay:
            await asyncio.sleep(self._stop_delay)
        if self._fail_stop:
            raise RuntimeError("private cleanup failure")


def run(coroutine: Coroutine[Any, Any, Any]) -> Any:
    """Run one async test scenario."""
    return asyncio.run(coroutine)


def create_runtime(
    components: tuple[RecordingComponent, ...],
    *,
    shutdown: ShutdownSignal | None = None,
    stop_timeout: float = 1,
) -> WorkerRuntime:
    settings = WorkerSettings(
        environment="test",
        worker_component_stop_timeout_seconds=stop_timeout,
    )
    return WorkerRuntime(
        settings=settings,
        context=WorkerContext.create(settings),
        shutdown_signal=shutdown or ShutdownSignal(),
        components=components,
    )


def test_components_start_in_order_and_stop_in_reverse() -> None:
    async def scenario() -> None:
        events: list[str] = []
        shutdown = ShutdownSignal()
        runtime = create_runtime(
            (
                RecordingComponent("first", events),
                RecordingComponent("second", events),
            ),
            shutdown=shutdown,
        )

        task = asyncio.create_task(runtime.run())
        await runtime.wait_until_ready()
        assert runtime.health().ready is True
        assert shutdown.request("test_complete") is True
        assert runtime.health().ready is False
        await task

        assert runtime.health().state is WorkerState.STOPPED
        assert runtime.health().shutdown_requested is True
        assert events == [
            "start:first:aios-worker",
            "start:second:aios-worker",
            "stop:second",
            "stop:first",
        ]

    run(scenario())


def test_startup_failure_cleans_started_components_and_fails() -> None:
    async def scenario() -> None:
        events: list[str] = []
        runtime = create_runtime(
            (
                RecordingComponent("started", events),
                RecordingComponent("failed", events, fail_start=True),
            )
        )

        with pytest.raises(RuntimeError, match="private startup failure"):
            await runtime.run()

        assert runtime.health().state is WorkerState.FAILED
        assert runtime.health().ready is False
        assert events == [
            "start:started:aios-worker",
            "start:failed:aios-worker",
            "stop:started",
        ]

    run(scenario())


def test_cleanup_continues_and_reports_all_failed_components() -> None:
    async def scenario() -> None:
        events: list[str] = []
        shutdown = ShutdownSignal()
        runtime = create_runtime(
            (
                RecordingComponent("first", events, fail_stop=True),
                RecordingComponent("second", events, fail_stop=True),
            ),
            shutdown=shutdown,
        )

        task = asyncio.create_task(runtime.run())
        await runtime.wait_until_ready()
        shutdown.request("test_complete")

        with pytest.raises(WorkerCleanupError) as captured:
            await task

        assert captured.value.failed_components == ("second", "first")
        assert "private cleanup failure" not in str(captured.value)
        assert runtime.lifecycle.state is WorkerState.FAILED
        assert events[-2:] == ["stop:second", "stop:first"]

    run(scenario())


def test_component_stop_timeout_is_reported_safely() -> None:
    async def scenario() -> None:
        events: list[str] = []
        shutdown = ShutdownSignal()
        runtime = create_runtime(
            (RecordingComponent("slow", events, stop_delay=0.1),),
            shutdown=shutdown,
            stop_timeout=0.001,
        )

        task = asyncio.create_task(runtime.run())
        await runtime.wait_until_ready()
        shutdown.request("test_complete")

        with pytest.raises(WorkerCleanupError, match="slow"):
            await task
        assert runtime.lifecycle.state is WorkerState.FAILED

    run(scenario())


def test_task_cancellation_cleans_up_and_propagates() -> None:
    async def scenario() -> None:
        events: list[str] = []
        runtime = create_runtime((RecordingComponent("component", events),))

        task = asyncio.create_task(runtime.run())
        await runtime.wait_until_ready()
        task.cancel()

        with pytest.raises(asyncio.CancelledError):
            await task

        assert runtime.lifecycle.state is WorkerState.STOPPED
        assert runtime.health().shutdown_requested is True
        assert events[-1] == "stop:component"

    run(scenario())


def test_cancellation_reports_cleanup_failure_with_cause() -> None:
    async def scenario() -> None:
        events: list[str] = []
        runtime = create_runtime((RecordingComponent("component", events, fail_stop=True),))

        task = asyncio.create_task(runtime.run())
        await runtime.wait_until_ready()
        task.cancel()

        with pytest.raises(WorkerCleanupError) as captured:
            await task

        assert isinstance(captured.value.__cause__, asyncio.CancelledError)
        assert captured.value.failed_components == ("component",)
        assert runtime.lifecycle.state is WorkerState.FAILED

    run(scenario())
