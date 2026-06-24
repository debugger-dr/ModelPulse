"""SQLAlchemy implementation of the model-registry repository port."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select

from modelpulse.app.core.exceptions import NotFoundError
from modelpulse.app.core.pagination import Page, PageParams
from modelpulse.app.domains.models.contracts.model import Model
from modelpulse.app.infrastructure.persistence.mappers.model_mapper import to_domain, to_orm
from modelpulse.app.infrastructure.persistence.orm.model import ModelORM
from modelpulse.app.infrastructure.persistence.repositories.base import SqlAlchemyRepository


class SqlAlchemyModelRepository(SqlAlchemyRepository[ModelORM]):
    """Persist and query registered models in PostgreSQL."""

    model = ModelORM

    async def get(self, entity_id: UUID) -> Model | None:
        """Return the model with the given identifier, or ``None``."""
        row = await self._get_by_id(entity_id)
        return to_domain(row) if row is not None else None

    async def list(self, *, page: PageParams) -> Page[Model]:
        """Return a page of models ordered by creation time, newest first."""
        rows = await self._list(page=page, order_by=ModelORM.created_at.desc())
        total = await self._count()
        return Page(
            items=tuple(to_domain(row) for row in rows),
            total=total,
            limit=page.limit,
            offset=page.offset,
        )

    async def add(self, entity: Model) -> Model:
        """Insert a new model row and return its persisted representation."""
        row = await self._add(to_orm(entity))
        return to_domain(row)

    async def update(self, entity: Model) -> Model:
        """Persist changes to an existing model row."""
        row = await self._get_by_id(entity.id)
        if row is None:
            raise NotFoundError("model not found", details={"model_id": str(entity.id)})
        row.status = entity.status
        row.description = entity.description
        row.extra_metadata = dict(entity.metadata)
        row.artifact_uri = entity.artifact_uri
        row.deployed_at = entity.deployed_at
        await self._session.flush()
        return to_domain(row)

    async def delete(self, entity_id: UUID) -> None:
        """Delete a model row by identifier."""
        row = await self._get_by_id(entity_id)
        if row is not None:
            await self._delete(row)

    async def get_by_name_version(self, name: str, version: str) -> Model | None:
        """Return the model matching a unique (name, version) pair."""
        statement = select(ModelORM).where(ModelORM.name == name, ModelORM.version == version)
        row = await self._session.scalar(statement)
        return to_domain(row) if row is not None else None
