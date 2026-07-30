"""Tests for safe normalized model errors."""

import pytest

from aios_ai_engine.errors import ModelErrorCode, ModelGatewayError


@pytest.mark.parametrize("code", list(ModelErrorCode))
def test_every_error_has_a_fixed_safe_public_message(code: ModelErrorCode) -> None:
    error = ModelGatewayError(code)

    assert str(error) == error.public_message
    assert error.public_message.endswith(".")
    assert "\n" not in error.public_message
    assert "{" not in error.public_message


@pytest.mark.parametrize(
    ("code", "retryable"),
    [
        (ModelErrorCode.PROFILE_NOT_FOUND, False),
        (ModelErrorCode.CAPABILITY_UNAVAILABLE, False),
        (ModelErrorCode.INVALID_REQUEST, False),
        (ModelErrorCode.RESOURCE_EXHAUSTED, True),
        (ModelErrorCode.TIMEOUT, True),
        (ModelErrorCode.CANCELLED, False),
        (ModelErrorCode.PROVIDER_UNAVAILABLE, True),
        (ModelErrorCode.PROVIDER_FAILURE, True),
    ],
)
def test_retry_policy_is_derived_from_error_code(
    code: ModelErrorCode,
    retryable: bool,
) -> None:
    assert ModelGatewayError(code).retryable is retryable
