"""SQLAlchemy unit of work.

Implements the :class:`~modelpulse.app.core.interfaces.unit_of_work.UnitOfWork` port so
service-layer operations spanning multiple repositories commit or roll back atomically.
"""

from __future__ import annotations

from types import TracebackType

from sqlalchemy.ext.asyncio import AsyncSession


class SqlAlchemyUnitOfWork:
    """Atomic transactional scope wrapping a single async session."""

    def __init__(self, session: AsyncSession) -> None:
        """Bind the unit of work to an active async session."""
        self._session = session

    async def __aenter__(self) -> SqlAlchemyUnitOfWork:
        """Enter the transactional scope."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Commit when the scope exits cleanly, otherwise roll back."""
        if exc_type is not None:
            await self.rollback()
        else:
            await self.commit()

    async def commit(self) -> None:
        """Persist all pending changes in the current scope."""
        await self._session.commit()

    async def rollback(self) -> None:
        """Discard all pending changes in the current scope."""
        await self._session.rollback()
