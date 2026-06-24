"""SQLAlchemy implementation of the model-registry repository port.

Reference implementation establishing the repository pattern: it extends the generic CRUD
base bound to :class:`ModelORM` and maps rows to domain contracts. Query bodies are
completed in Phase 1; the type-level contract (ports, base, model binding) is final.
"""

from __future__ import annotations

from uuid import UUID

from modelpulse.app.core.pagination import Page, PageParams
from modelpulse.app.domains.models.contracts.model import Model
from modelpulse.app.infrastructure.persistence.orm.model import ModelORM
from modelpulse.app.infrastructure.persistence.repositories.base import SqlAlchemyRepository


class SqlAlchemyModelRepository(SqlAlchemyRepository[ModelORM]):
    """Persist and query registered models in PostgreSQL."""

    model = ModelORM

    async def get(self, entity_id: UUID) -> Model | None:
        """Return the model with the given identifier, or ``None``."""
        raise NotImplementedError

    async def list(self, *, page: PageParams) -> Page[Model]:
        """Return a page of models ordered by creation time."""
        raise NotImplementedError

    async def add(self, entity: Model) -> Model:
        """Insert a new model row."""
        raise NotImplementedError

    async def update(self, entity: Model) -> Model:
        """Persist changes to an existing model row."""
        raise NotImplementedError

    async def delete(self, entity_id: UUID) -> None:
        """Delete a model row by identifier."""
        raise NotImplementedError

    async def get_by_name_version(self, name: str, version: str) -> Model | None:
        """Return the model matching a unique (name, version) pair."""
        raise NotImplementedError
