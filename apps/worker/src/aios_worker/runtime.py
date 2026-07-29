"""Worker runtime lifecycle and component coordination."""

import asyncio
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from aios_worker.config import WorkerSettings
from aios_worker.context import WorkerContext
from aios_worker.lifecycle import WorkerLifecycle, WorkerState
from aios_worker.shutdown import ShutdownSignal


class WorkerComponent(Protocol):
    """Lifecycle contract for worker-owned infrastructure components."""

    @property
    def name(self) -> str:
        """Return a stable safe component name."""

    async def start(self, context: WorkerContext) -> None:
        """Acquire resources and become ready."""

    async def stop(self) -> None:
        """Release acquired resources."""


class WorkerCleanupError(RuntimeError):
    """Raised after cleanup completes with one or more component failures."""

    def __init__(self, failed_components: tuple[str, ...]) -> None:
        self.failed_components = failed_components
        joined = ", ".join(failed_components)
        super().__init__(f"worker component cleanup failed: {joined}")


@dataclass(frozen=True, slots=True)
class WorkerHealth:
    """Safe worker health snapshot."""

    state: WorkerState
    ready: bool
    shutdown_requested: bool


class WorkerRuntime:
    """Start, supervise, and stop injected worker components."""

    def __init__(
        self,
        *,
        settings: WorkerSettings,
        context: WorkerContext,
        shutdown_signal: ShutdownSignal,
        components: Sequence[WorkerComponent] = (),
    ) -> None:
        self._settings = settings
        self._context = context
        self._shutdown_signal = shutdown_signal
        self._components = tuple(components)
        self._started_components: list[WorkerComponent] = []
        self._lifecycle = WorkerLifecycle()
        self._ready_event = asyncio.Event()

    @property
    def lifecycle(self) -> WorkerLifecycle:
        """Expose read-only lifecycle observations and controlled transitions."""
        return self._lifecycle

    def health(self) -> WorkerHealth:
        """Return a safe instantaneous health snapshot."""
        state = self._lifecycle.state
        return WorkerHealth(
            state=state,
            ready=state is WorkerState.READY and not self._shutdown_signal.requested,
            shutdown_requested=self._shutdown_signal.requested,
        )

    async def wait_until_ready(self) -> None:
        """Wait until startup succeeds."""
        await self._ready_event.wait()

    async def run(self) -> None:
        """Run until cooperative shutdown or task cancellation."""
        self._lifecycle.transition_to(WorkerState.STARTING)
        try:
            await self._start_components()
            self._lifecycle.transition_to(WorkerState.READY)
            self._ready_event.set()
            await self._shutdown_signal.wait()
        except asyncio.CancelledError as cancellation_error:
            self._shutdown_signal.request("task_cancelled")
            cleanup_error = await self._shutdown()
            if cleanup_error is not None:
                raise cleanup_error from cancellation_error
            raise
        except Exception:
            await self._fail_after_cleanup()
            raise
        else:
            cleanup_error = await self._shutdown()
            if cleanup_error is not None:
                raise cleanup_error

    async def _start_components(self) -> None:
        for component in self._components:
            await component.start(self._context)
            self._started_components.append(component)

    async def _shutdown(self) -> WorkerCleanupError | None:
        self._lifecycle.transition_to(WorkerState.STOPPING)
        failed_components = await self._stop_started_components()
        if failed_components:
            self._lifecycle.transition_to(WorkerState.FAILED)
            return WorkerCleanupError(failed_components)
        self._lifecycle.transition_to(WorkerState.STOPPED)
        return None

    async def _fail_after_cleanup(self) -> None:
        self._lifecycle.transition_to(WorkerState.STOPPING)
        await self._stop_started_components()
        self._lifecycle.transition_to(WorkerState.FAILED)

    async def _stop_started_components(self) -> tuple[str, ...]:
        failures: list[str] = []
        for component in reversed(self._started_components):
            try:
                await asyncio.wait_for(
                    component.stop(),
                    timeout=self._settings.worker_component_stop_timeout_seconds,
                )
            except Exception:
                failures.append(component.name)
        self._started_components.clear()
        return tuple(failures)
