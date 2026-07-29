"""Tests for worker lifecycle invariants."""

import pytest

from aios_worker.lifecycle import (
    InvalidLifecycleTransition,
    WorkerLifecycle,
    WorkerState,
)


def test_normal_lifecycle_records_immutable_history() -> None:
    lifecycle = WorkerLifecycle()

    lifecycle.transition_to(WorkerState.STARTING)
    lifecycle.transition_to(WorkerState.READY)
    lifecycle.transition_to(WorkerState.STOPPING)
    lifecycle.transition_to(WorkerState.STOPPED)

    assert lifecycle.state is WorkerState.STOPPED
    assert lifecycle.history == (
        WorkerState.CREATED,
        WorkerState.STARTING,
        WorkerState.READY,
        WorkerState.STOPPING,
        WorkerState.STOPPED,
    )


@pytest.mark.parametrize(
    ("starting_state", "next_state"),
    [
        (WorkerState.STARTING, WorkerState.STOPPING),
        (WorkerState.STARTING, WorkerState.FAILED),
        (WorkerState.READY, WorkerState.FAILED),
        (WorkerState.STOPPING, WorkerState.FAILED),
    ],
)
def test_alternate_allowed_transitions(
    starting_state: WorkerState,
    next_state: WorkerState,
) -> None:
    lifecycle = WorkerLifecycle()
    lifecycle.transition_to(WorkerState.STARTING)
    if starting_state is WorkerState.READY:
        lifecycle.transition_to(WorkerState.READY)
    elif starting_state is WorkerState.STOPPING:
        lifecycle.transition_to(WorkerState.STOPPING)

    lifecycle.transition_to(next_state)

    assert lifecycle.state is next_state


@pytest.mark.parametrize("terminal_state", [WorkerState.STOPPED, WorkerState.FAILED])
def test_terminal_states_reject_transitions(terminal_state: WorkerState) -> None:
    lifecycle = WorkerLifecycle()
    lifecycle.transition_to(WorkerState.STARTING)
    lifecycle.transition_to(WorkerState.STOPPING)
    lifecycle.transition_to(terminal_state)

    with pytest.raises(InvalidLifecycleTransition, match="invalid worker lifecycle"):
        lifecycle.transition_to(WorkerState.READY)


def test_created_rejects_skipping_startup() -> None:
    lifecycle = WorkerLifecycle()

    with pytest.raises(InvalidLifecycleTransition):
        lifecycle.transition_to(WorkerState.READY)
