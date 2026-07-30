"""Safe database readiness probe."""

import asyncio
import logging
from dataclasses import dataclass
from time import perf_counter

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine

from aios_observability.logging import log_event

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class DatabaseStatus:
    """Non-sensitive database availability result."""

    ready: bool
    message: str


class DatabaseReadinessProbe:
    """Execute one bounded, read-only PostgreSQL readiness query."""

    def __init__(self, engine: AsyncEngine, timeout_seconds: float = 2.0) -> None:
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        self._engine = engine
        self._timeout_seconds = timeout_seconds

    async def check(self) -> DatabaseStatus:
        """Return a safe result for success, timeout, or driver failure."""
        started = perf_counter()
        try:
            async with asyncio.timeout(self._timeout_seconds):
                async with self._engine.connect() as connection:
                    value = await connection.scalar(text("SELECT 1"))
        except (TimeoutError, SQLAlchemyError):
            log_event(
                logger,
                logging.WARNING,
                "database.readiness.completed",
                outcome="unavailable",
                duration_ms=(perf_counter() - started) * 1000,
            )
            return DatabaseStatus(ready=False, message="unavailable")
        if value != 1:
            log_event(
                logger,
                logging.WARNING,
                "database.readiness.completed",
                outcome="failure",
                duration_ms=(perf_counter() - started) * 1000,
            )
            return DatabaseStatus(ready=False, message="invalid response")
        log_event(
            logger,
            logging.INFO,
            "database.readiness.completed",
            outcome="success",
            duration_ms=(perf_counter() - started) * 1000,
        )
        return DatabaseStatus(ready=True, message="available")
