"""Tests for resource telemetry value objects."""

from datetime import UTC, datetime

import pytest

from aios_observability.telemetry import ResourceSnapshot


def test_resource_snapshot_preserves_explicit_units() -> None:
    observed_at = datetime.now(UTC)
    snapshot = ResourceSnapshot(
        observed_at=observed_at,
        available=True,
        process_rss_bytes=1024,
        process_cpu_seconds=1.5,
        process_thread_count=4,
        process_open_file_count=8,
        system_memory_pressure="normal",
        system_swap_used_bytes=0,
    )

    assert snapshot.observed_at is observed_at
    assert snapshot.process_rss_bytes == 1024


def test_resource_snapshot_rejects_negative_values() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        ResourceSnapshot(
            observed_at=datetime.now(UTC),
            available=False,
            process_rss_bytes=-1,
        )


def test_resource_snapshot_requires_timezone() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        ResourceSnapshot(observed_at=datetime(2026, 1, 1), available=False)
