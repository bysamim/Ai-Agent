"""Framework-independent health evaluation."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class ReadinessResult:
    """Safe readiness state for one required dependency."""

    name: str
    ready: bool
    message: str


class ReadinessCheck(Protocol):
    """Contract implemented by required infrastructure health checks."""

    @property
    def name(self) -> str:
        """Return a stable, non-sensitive check name."""

    async def check(self) -> ReadinessResult:
        """Evaluate readiness without raising expected availability failures."""


@dataclass(frozen=True, slots=True)
class ReadinessReport:
    """Aggregate readiness state."""

    ready: bool
    checks: tuple[ReadinessResult, ...]


class HealthService:
    """Evaluate required dependencies without transport concerns."""

    def __init__(self, checks: tuple[ReadinessCheck, ...] = ()) -> None:
        self._checks = checks

    async def readiness(self) -> ReadinessReport:
        """Run configured checks and contain unexpected adapter failures."""
        results: list[ReadinessResult] = []
        for readiness_check in self._checks:
            try:
                result = await readiness_check.check()
            except Exception:
                result = ReadinessResult(
                    name=readiness_check.name,
                    ready=False,
                    message="check failed",
                )
            results.append(result)

        return ReadinessReport(
            ready=all(result.ready for result in results),
            checks=tuple(results),
        )
