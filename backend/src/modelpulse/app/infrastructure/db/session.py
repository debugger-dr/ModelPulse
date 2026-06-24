"""Async database connection management.

The :class:`Database` owns the engine and session factory for the application lifetime. It
is created once during the application lifespan, stored on ``app.state`` and disposed on
shutdown. Request-scoped sessions are obtained through the :meth:`Database.session`
context manager, which rolls back on error and always closes the session.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from modelpulse.app.core.config import Settings


class Database:
    """Owns the async engine and session factory for the application lifetime."""

    def __init__(self, settings: Settings) -> None:
        """Create the engine and session factory from application settings."""
        self._engine: AsyncEngine = create_async_engine(
            settings.database.async_dsn,
            echo=settings.database.echo,
            pool_size=settings.database.pool_size,
            max_overflow=settings.database.max_overflow,
            pool_pre_ping=True,
        )
        self._session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
            bind=self._engine,
            expire_on_commit=False,
            autoflush=False,
        )

    @property
    def engine(self) -> AsyncEngine:
        """Return the underlying async engine."""
        return self._engine

    @property
    def session_factory(self) -> async_sessionmaker[AsyncSession]:
        """Return the session factory for constructing sessions and units of work."""
        return self._session_factory

    @asynccontextmanager
    async def session(self) -> AsyncIterator[AsyncSession]:
        """Yield a request-scoped session, rolling back on error and always closing."""
        async with self._session_factory() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise

    async def check_connection(self) -> None:
        """Run a trivial query to verify database connectivity."""
        async with self._engine.connect() as connection:
            await connection.execute(text("SELECT 1"))

    async def dispose(self) -> None:
        """Dispose the engine and release all pooled connections."""
        await self._engine.dispose()
