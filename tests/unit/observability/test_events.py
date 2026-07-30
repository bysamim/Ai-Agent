"""Tests for structured event validation."""

import pytest

from aios_observability.events import Event, validate_correlation_id, validate_name


def test_event_accepts_safe_optional_fields() -> None:
    event = Event(
        name="api.request.completed",
        correlation_id="run:123",
        outcome="success",
        duration_ms=1.25,
    )

    assert event.name == "api.request.completed"
    assert validate_name("aios-api", "service") == "aios-api"
    assert validate_correlation_id(None) is None


@pytest.mark.parametrize("name", ["", "UPPER", "contains space", "x" * 65])
def test_name_rejects_unstable_values(name: str) -> None:
    with pytest.raises(ValueError, match="invalid format"):
        validate_name(name, "event")


@pytest.mark.parametrize("duration", [-1, float("nan"), float("inf")])
def test_correlation_and_duration_reject_invalid_values(duration: float) -> None:
    with pytest.raises(ValueError, match="correlation_id"):
        Event(name="event.valid", correlation_id="bad value")
    with pytest.raises(ValueError, match="finite and non-negative"):
        Event(name="event.valid", duration_ms=duration)
