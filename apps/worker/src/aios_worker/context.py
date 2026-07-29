"""Safe immutable worker execution context."""

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4

from aios_worker import __version__
from aios_worker.config import WorkerSettings


@dataclass(frozen=True, slots=True)
class WorkerContext:
    """Identity and safe metadata for one worker process run."""

    instance_id: UUID
    service: str
    version: str
    environment: str
    started_at: datetime

    @classmethod
    def create(cls, settings: WorkerSettings) -> "WorkerContext":
        """Create a context with a new identifier and UTC timestamp."""
        return cls(
            instance_id=uuid4(),
            service=settings.worker_name,
            version=__version__,
            environment=settings.environment,
            started_at=datetime.now(UTC),
        )

    def as_log_context(self) -> dict[str, str]:
        """Return explicitly allowlisted structured logging metadata."""
        return {
            "worker_instance_id": str(self.instance_id),
            "service": self.service,
            "version": self.version,
            "environment": self.environment,
            "started_at": self.started_at.isoformat(),
        }
