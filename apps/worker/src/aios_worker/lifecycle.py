"""Worker lifecycle state machine."""

from enum import StrEnum


class WorkerState(StrEnum):
    """Observable worker process states."""

    CREATED = "created"
    STARTING = "starting"
    READY = "ready"
    STOPPING = "stopping"
    STOPPED = "stopped"
    FAILED = "failed"


class InvalidLifecycleTransition(RuntimeError):
    """Raised when code attempts an impossible worker state transition."""


_ALLOWED_TRANSITIONS: dict[WorkerState, frozenset[WorkerState]] = {
    WorkerState.CREATED: frozenset({WorkerState.STARTING}),
    WorkerState.STARTING: frozenset(
        {
            WorkerState.READY,
            WorkerState.STOPPING,
            WorkerState.FAILED,
        }
    ),
    WorkerState.READY: frozenset({WorkerState.STOPPING, WorkerState.FAILED}),
    WorkerState.STOPPING: frozenset({WorkerState.STOPPED, WorkerState.FAILED}),
    WorkerState.STOPPED: frozenset(),
    WorkerState.FAILED: frozenset(),
}


class WorkerLifecycle:
    """Record and enforce worker lifecycle transitions."""

    def __init__(self) -> None:
        self._state = WorkerState.CREATED
        self._history = [self._state]

    @property
    def state(self) -> WorkerState:
        """Return the current lifecycle state."""
        return self._state

    @property
    def history(self) -> tuple[WorkerState, ...]:
        """Return an immutable state history."""
        return tuple(self._history)

    def transition_to(self, next_state: WorkerState) -> None:
        """Apply one allowed transition."""
        if next_state not in _ALLOWED_TRANSITIONS[self._state]:
            message = f"invalid worker lifecycle transition: {self._state} -> {next_state}"
            raise InvalidLifecycleTransition(message)
        self._state = next_state
        self._history.append(next_state)
