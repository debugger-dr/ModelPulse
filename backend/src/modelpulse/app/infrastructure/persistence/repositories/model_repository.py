"""SQLAlchemy implementation of the model-registry repository port."""

from __future__ import annotations

from typing import Any

from sqlalchemy import ColumnElement, select

from modelpulse.app.core.exceptions import NotFoundError
from modelpulse.app.domains.models.contracts.model import Model
from modelpulse.app.infrastructure.persistence.mappers.model_mapper import to_domain, to_orm
from modelpulse.app.infrastructure.persistence.orm.model import ModelORM
from modelpulse.app.infrastructure.persistence.repositories.base import MappedRepository


class SqlAlchemyModelRepository(MappedRepository[ModelORM, Model]):
    """Persist and query registered models in PostgreSQL."""

    model = ModelORM

    def _to_domain(self, row: ModelORM) -> Model:
        return to_domain(row)

    def _to_orm(self, entity: Model) -> ModelORM:
        return to_orm(entity)

    @property
    def _default_order(self) -> ColumnElement[Any]:
        return ModelORM.created_at.desc()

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

    async def get_by_name_version(self, name: str, version: str) -> Model | None:
        """Return the model matching a unique (name, version) pair."""
        statement = select(ModelORM).where(ModelORM.name == name, ModelORM.version == version)
        row = await self._session.scalar(statement)
        return to_domain(row) if row is not None else None
