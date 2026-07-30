"""Resource-admission contracts for bounded local inference."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from types import TracebackType
from typing import Protocol
from uuid import UUID

from aios_ai_engine.capabilities import ModelProfileId


class WorkloadClass(StrEnum):
    """Resource classes controlled by the platform scheduler."""

    INTERACTIVE_GENERATION = "interactive_generation"


@dataclass(frozen=True, slots=True)
class AdmissionRequest:
    """Bounded capacity request for one local model operation."""

    request_id: UUID
    profile: ModelProfileId
    workload: WorkloadClass = WorkloadClass.INTERACTIVE_GENERATION
    heavy_slots: int = 1

    def __post_init__(self) -> None:
        if self.heavy_slots != 1:
            raise ValueError("interactive generation requires exactly one heavy slot")


class ResourceLease(Protocol):
    """Idempotently releasable capacity lease."""

    @property
    def released(self) -> bool:
        """Return whether capacity has been released."""
        ...

    async def release(self) -> None:
        """Release capacity; repeated calls must be safe."""
        ...

    async def __aenter__(self) -> ResourceLease:
        """Enter the acquired lease context."""
        ...

    async def __aexit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Release capacity on every exit path."""
        ...


class ResourceAdmissionController(Protocol):
    """Port that either acquires bounded capacity or raises a gateway error."""

    async def acquire(self, request: AdmissionRequest) -> ResourceLease:
        """Acquire one resource lease for the request."""
        ...
