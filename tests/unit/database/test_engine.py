"""Tests for lazy, bounded engine construction."""

from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from aios_database.config import DatabaseSettings
from aios_database.engine import create_database_engine, create_session_factory


def test_engine_and_session_factory_are_bounded(tmp_path: Path) -> None:
    secret = tmp_path / "password"
    secret.write_text("secret", encoding="utf-8")
    secret.chmod(0o600)
    settings = DatabaseSettings(password_file=secret, pool_size=3, max_overflow=1)

    engine = create_database_engine(settings)
    factory = create_session_factory(engine)

    assert "Pool size: 3" in engine.pool.status()
    assert "Current Overflow: -3" in engine.pool.status()
    assert factory.class_ is AsyncSession
    assert factory.kw["expire_on_commit"] is False
    assert factory.kw["autoflush"] is False
