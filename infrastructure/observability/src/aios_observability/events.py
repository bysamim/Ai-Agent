"""Validated structured event fields."""

import re
from dataclasses import dataclass, field
from math import isfinite
from typing import Any, Literal

_NAME_PATTERN = re.compile(r"^[a-z][a-z0-9_.-]{0,63}$")
_CORRELATION_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$")
Outcome = Literal["success", "failure", "unavailable", "cancelled"]


def validate_name(value: str, field_name: str) -> str:
    """Validate a stable low-cardinality service or event name."""
    if not _NAME_PATTERN.fullmatch(value):
        raise ValueError(f"{field_name} has an invalid format")
    return value


def validate_correlation_id(value: str | None) -> str | None:
    """Validate an optional bounded correlation identifier."""
    if value is not None and not _CORRELATION_PATTERN.fullmatch(value):
        raise ValueError("correlation_id has an invalid format")
    return value


@dataclass(frozen=True, slots=True)
class Event:
    """One safe structured operational event."""

    name: str
    message: str | None = None
    correlation_id: str | None = None
    outcome: Outcome | None = None
    duration_ms: float | None = None
    details: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        validate_name(self.name, "event")
        validate_correlation_id(self.correlation_id)
        if self.duration_ms is not None and (
            self.duration_ms < 0 or not isfinite(self.duration_ms)
        ):
            raise ValueError("duration_ms must be finite and non-negative")
