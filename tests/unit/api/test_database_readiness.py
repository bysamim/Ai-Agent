"""Tests for the API database readiness adapter."""

from typing import Any, cast

import pytest

from aios_api.adapters.database_readiness import DatabaseReadinessCheck
from aios_database.readiness import DatabaseReadinessProbe, DatabaseStatus


class FakeProbe:
    """Return one controlled database status."""

    def __init__(self, status: DatabaseStatus) -> None:
        self.status = status

    async def check(self) -> DatabaseStatus:
        return self.status


@pytest.mark.anyio
async def test_database_status_maps_to_api_contract() -> None:
    probe = cast(DatabaseReadinessProbe, cast(Any, FakeProbe(DatabaseStatus(True, "available"))))
    check = DatabaseReadinessCheck(probe)

    result = await check.check()

    assert check.name == "database"
    assert result.name == "database"
    assert result.ready is True
    assert result.message == "available"
