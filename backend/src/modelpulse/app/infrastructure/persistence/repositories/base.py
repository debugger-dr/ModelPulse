"""Generic base for SQLAlchemy repository implementations.

Provides reusable, typed CRUD primitives over ORM rows. Concrete repositories set
``model`` to their ORM class, extend this base, and map ORM rows to domain contracts. This
keeps query construction in one place and the repository ports free of SQLAlchemy.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Generic, TypeVar
from uuid import UUID

from sqlalchemy import ColumnElement, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from modelpulse.app.core.pagination import PageParams
from modelpulse.app.infrastructure.db.base import Base

OrmModelT = TypeVar("OrmModelT", bound=Base)


class SqlAlchemyRepository(Generic[OrmModelT]):
    """Reusable CRUD primitives bound to a single ORM model and session."""

    model: type[OrmModelT]

    def __init__(self, session: AsyncSession) -> None:
        """Bind the repository to an active async session."""
        self._session = session

    async def _get_by_id(self, entity_id: UUID) -> OrmModelT | None:
        """Return a row by primary key, or ``None`` if it does not exist."""
        return await self._session.get(self.model, entity_id)

    async def _add(self, row: OrmModelT) -> OrmModelT:
        """Add a new row and flush so server defaults are populated."""
        self._session.add(row)
        await self._session.flush()
        await self._session.refresh(row)
        return row

    async def _delete(self, row: OrmModelT) -> None:
        """Delete a row and flush the change."""
        await self._session.delete(row)
        await self._session.flush()

    async def _list(
        self,
        *,
        page: PageParams,
        order_by: ColumnElement[Any] | None = None,
    ) -> Sequence[OrmModelT]:
        """Return a page of rows, optionally ordered."""
        statement = select(self.model)
        if order_by is not None:
            statement = statement.order_by(order_by)
        statement = statement.limit(page.limit).offset(page.offset)
        result = await self._session.scalars(statement)
        return result.all()

    async def _count(self) -> int:
        """Return the total number of rows for the bound model."""
        total = await self._session.scalar(select(func.count()).select_from(self.model))
        return int(total or 0)
