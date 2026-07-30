"""Resource telemetry contracts without unverified collectors."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True, slots=True)
class ResourceSnapshot:
    """Unit-explicit process and system resource observations."""

    observed_at: datetime
    available: bool
    process_rss_bytes: int | None = None
    process_cpu_seconds: float | None = None
    process_thread_count: int | None = None
    process_open_file_count: int | None = None
    system_memory_pressure: str | None = None
    system_swap_used_bytes: int | None = None

    def __post_init__(self) -> None:
        if self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        numeric_values = (
            self.process_rss_bytes,
            self.process_cpu_seconds,
            self.process_thread_count,
            self.process_open_file_count,
            self.system_swap_used_bytes,
        )
        if any(value is not None and value < 0 for value in numeric_values):
            raise ValueError("resource values must be non-negative")


class ResourceTelemetry(Protocol):
    """Port implemented by a future target-validated platform collector."""

    def snapshot(self) -> ResourceSnapshot:
        """Return a bounded instantaneous observation."""
