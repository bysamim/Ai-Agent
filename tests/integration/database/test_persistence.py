"""Integration checks against the approved local PostgreSQL service."""

import os

import pytest
from sqlalchemy import text

from aios_database.config import DatabaseSettings
from aios_database.engine import create_database_engine, create_session_factory
from aios_database.readiness import DatabaseReadinessProbe
from aios_database.transaction import session_scope

pytestmark = [
    pytest.mark.database,
    pytest.mark.skipif(
        os.environ.get("AIOS_RUN_DATABASE_TESTS") != "1",
        reason="real database tests require explicit opt-in",
    ),
]


@pytest.mark.anyio
async def test_postgresql_vector_migration_and_readiness() -> None:
    engine = create_database_engine(DatabaseSettings())
    try:
        async with engine.connect() as connection:
            version = await connection.scalar(text("SHOW server_version"))
            vector_version = await connection.scalar(
                text("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
            )
            migration = await connection.scalar(
                text("SELECT version_num FROM public.alembic_version")
            )
            schema_owner = await connection.scalar(
                text(
                    "SELECT pg_get_userbyid(nspowner) "
                    "FROM pg_namespace WHERE nspname = 'aios_system'"
                )
            )
        status = await DatabaseReadinessProbe(engine).check()
    finally:
        await engine.dispose()

    assert str(version).startswith("17.")
    assert vector_version == "0.8.2"
    assert migration == "0001_database_baseline"
    assert schema_owner == "aios_owner"
    assert status.ready is True


@pytest.mark.anyio
async def test_transaction_commit_and_rollback() -> None:
    engine = create_database_engine(DatabaseSettings())
    factory = create_session_factory(engine)
    try:
        async with engine.begin() as connection:
            await connection.execute(text("DELETE FROM aios_system.integration_transaction_check"))

        async with session_scope(factory) as session:
            await session.execute(
                text(
                    "INSERT INTO aios_system.integration_transaction_check (marker) "
                    "VALUES ('committed')"
                )
            )

        async with engine.connect() as connection:
            committed = await connection.scalar(
                text(
                    "SELECT marker FROM aios_system.integration_transaction_check "
                    "WHERE marker = 'committed'"
                )
            )

        with pytest.raises(RuntimeError, match="force rollback"):
            async with session_scope(factory) as session:
                await session.execute(
                    text(
                        "INSERT INTO aios_system.integration_transaction_check (marker) "
                        "VALUES ('rolled-back')"
                    )
                )
                raise RuntimeError("force rollback")

        async with engine.connect() as connection:
            rolled_back = await connection.scalar(
                text(
                    "SELECT marker FROM aios_system.integration_transaction_check "
                    "WHERE marker = 'rolled-back'"
                )
            )
    finally:
        await engine.dispose()

    assert committed == "committed"
    assert rolled_back is None
