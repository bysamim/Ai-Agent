"""Tests for cooperative generation cancellation."""

import asyncio

import pytest

from aios_ai_engine.cancellation import CancellationReason, CancellationSource
from aios_ai_engine.errors import ModelErrorCode, ModelGatewayError


def test_cancellation_is_sticky_idempotent_and_safe() -> None:
    source = CancellationSource()
    token = source.token

    initially_cancelled = token.is_cancelled
    assert not initially_cancelled
    token.raise_if_cancelled()
    first_request = source.cancel(CancellationReason.USER_REQUEST)
    duplicate_request = source.cancel(CancellationReason.SERVICE_SHUTDOWN)
    assert first_request
    finally_cancelled = token.is_cancelled
    assert finally_cancelled
    cancellation_reason = token.reason
    assert cancellation_reason is CancellationReason.USER_REQUEST
    assert not duplicate_request

    with pytest.raises(ModelGatewayError) as cancellation:
        token.raise_if_cancelled()
    assert cancellation.value.code is ModelErrorCode.CANCELLED


def test_new_token_has_no_cancellation_reason() -> None:
    assert CancellationSource().token.reason is None


def test_wait_returns_the_first_cancellation_reason() -> None:
    async def exercise() -> None:
        source = CancellationSource()
        waiter = asyncio.create_task(source.token.wait())
        await asyncio.sleep(0)

        source.cancel(CancellationReason.CLIENT_DISCONNECT)

        assert await waiter is CancellationReason.CLIENT_DISCONNECT

    asyncio.run(exercise())
