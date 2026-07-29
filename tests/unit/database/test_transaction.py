"""Tests for transaction lifecycle semantics."""

from typing import Any, cast

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from aios_database.transaction import session_scope


class FakeTransaction:
    """Record transaction exit state."""

    def __init__(self, events: list[str]) -> None:
        self.events = events

    async def __aenter__(self) -> None:
        self.events.append("begin")

    async def __aexit__(
        self,
        exception_type: type[BaseException] | None,
        _exception: BaseException | None,
        _traceback: object,
    ) -> None:
        self.events.append("commit" if exception_type is None else "rollback")


class FakeSession:
    """Record session and transaction lifecycle."""

    def __init__(self, events: list[str]) -> None:
        self.events = events

    async def __aenter__(self) -> "FakeSession":
        self.events.append("open")
        return self

    async def __aexit__(self, *_args: object) -> None:
        self.events.append("close")

    def begin(self) -> FakeTransaction:
        return FakeTransaction(self.events)


class FakeSessionFactory:
    """Create one fake session."""

    def __init__(self, events: list[str]) -> None:
        self.events = events

    def __call__(self) -> FakeSession:
        return FakeSession(self.events)


def factory_with(events: list[str]) -> async_sessionmaker[AsyncSession]:
    """Cast the deliberately small factory fake."""
    return cast(async_sessionmaker[AsyncSession], cast(Any, FakeSessionFactory(events)))


@pytest.mark.anyio
async def test_session_scope_commits_and_closes() -> None:
    events: list[str] = []

    async with session_scope(factory_with(events)):
        events.append("work")

    assert events == ["open", "begin", "work", "commit", "close"]


@pytest.mark.anyio
async def test_session_scope_rolls_back_and_closes() -> None:
    events: list[str] = []

    with pytest.raises(RuntimeError, match="failure"):
        async with session_scope(factory_with(events)):
            events.append("work")
            raise RuntimeError("failure")

    assert events == ["open", "begin", "work", "rollback", "close"]
