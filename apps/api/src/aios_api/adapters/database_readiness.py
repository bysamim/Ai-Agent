"""Translate database health into the API readiness contract."""

from dataclasses import dataclass

from aios_api.application.health import ReadinessResult
from aios_database.readiness import DatabaseReadinessProbe


@dataclass(frozen=True, slots=True)
class DatabaseReadinessCheck:
    """API readiness adapter for the database probe."""

    probe: DatabaseReadinessProbe

    @property
    def name(self) -> str:
        """Return the stable public dependency name."""
        return "database"

    async def check(self) -> ReadinessResult:
        """Map the infrastructure status to a safe application result."""
        status = await self.probe.check()
        return ReadinessResult(
            name=self.name,
            ready=status.ready,
            message=status.message,
        )
