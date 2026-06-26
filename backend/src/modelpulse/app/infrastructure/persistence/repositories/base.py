"""Generic bases for SQLAlchemy repository implementations.

``SqlAlchemyRepository`` provides reusable, typed query primitives over ORM rows.
``MappedRepository`` builds on it to implement the identical CRUD operations every
entity repository needs (get / list / add / delete) once, mapping rows to domain
contracts via two small hooks. Concrete repositories then carry only their
entity-specific queries and update semantics.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Any, Generic, TypeVar
from uuid import UUID

from sqlalchemy import ColumnElement, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from modelpulse.app.core.pagination import Page, PageParams
from modelpulse.app.infrastructure.db.base import Base

OrmModelT = TypeVar("OrmModelT", bound=Base)
DomainT = TypeVar("DomainT")


class SqlAlchemyRepository(Generic[OrmModelT]):
    """Reusable query primitives bound to a single ORM model and session."""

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


class MappedRepository(SqlAlchemyRepository[OrmModelT], Generic[OrmModelT, DomainT], ABC):
    """CRUD repository that maps ORM rows to and from a domain contract."""

    @abstractmethod
    def _to_domain(self, row: OrmModelT) -> DomainT:
        """Map a persisted row to its domain contract."""

    @abstractmethod
    def _to_orm(self, entity: DomainT) -> OrmModelT:
        """Map a domain entity to a persistable row."""

    @property
    @abstractmethod
    def _default_order(self) -> ColumnElement[Any]:
        """The default ordering applied when listing entities."""

    async def get(self, entity_id: UUID) -> DomainT | None:
        """Return the entity with the given identifier, or ``None``."""
        row = await self._get_by_id(entity_id)
        return self._to_domain(row) if row is not None else None

    async def list(self, *, page: PageParams) -> Page[DomainT]:
        """Return a page of entities in the repository's default order."""
        rows = await self._list(page=page, order_by=self._default_order)
        total = await self._count()
        return Page(
            items=tuple(self._to_domain(row) for row in rows),
            total=total,
            limit=page.limit,
            offset=page.offset,
        )

    async def add(self, entity: DomainT) -> DomainT:
        """Insert a new entity and return its persisted representation."""
        row = await self._add(self._to_orm(entity))
        return self._to_domain(row)

    async def delete(self, entity_id: UUID) -> None:
        """Delete an entity by identifier."""
        row = await self._get_by_id(entity_id)
        if row is not None:
            await self._delete(row)
