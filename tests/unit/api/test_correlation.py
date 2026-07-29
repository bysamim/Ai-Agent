"""Tests for correlation identifier normalization and context."""

from uuid import UUID, uuid4

import pytest

from aios_api.middleware.correlation import (
    get_correlation_id,
    normalize_correlation_id,
)


def test_canonical_uuid_is_reused() -> None:
    supplied = str(uuid4())

    assert normalize_correlation_id(supplied) == supplied


def test_uppercase_uuid_is_normalized() -> None:
    supplied = str(uuid4()).upper()

    assert normalize_correlation_id(supplied) == supplied.lower()


@pytest.mark.parametrize(
    "supplied",
    [None, "", "not-a-uuid", "value\r\ninjected", f"{{{uuid4()}}}"],
)
def test_invalid_values_are_replaced(supplied: str | None) -> None:
    generated = normalize_correlation_id(supplied)

    assert str(UUID(generated)) == generated
    assert generated != supplied


def test_context_is_empty_outside_request() -> None:
    assert get_correlation_id() is None
