"""Tests for safe worker execution context."""

from datetime import UTC
from uuid import UUID

from aios_worker.config import WorkerSettings
from aios_worker.context import WorkerContext


def test_context_is_uuid_based_utc_and_allowlisted() -> None:
    context = WorkerContext.create(WorkerSettings(environment="test", worker_name="test-worker"))

    assert isinstance(context.instance_id, UUID)
    assert context.started_at.tzinfo is UTC
    assert context.as_log_context() == {
        "worker_instance_id": str(context.instance_id),
        "service": "test-worker",
        "version": "0.1.0",
        "environment": "test",
        "started_at": context.started_at.isoformat(),
    }
