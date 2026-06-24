"""Model-registry service."""

from __future__ import annotations

from uuid import UUID

from modelpulse.app.core.enums import TaskType
from modelpulse.app.core.pagination import Page, PageParams
from modelpulse.app.domains.models.contracts.model import ColumnMapping, Model
from modelpulse.app.domains.models.repositories.model_repository import (
    ColumnMappingRepository,
    ModelRepository,
)


class ModelService:
    """Register and manage models under monitoring."""

    def __init__(
        self,
        *,
        model_repository: ModelRepository,
        column_mapping_repository: ColumnMappingRepository,
    ) -> None:
        """Wire the service with its repositories."""
        self._model_repository = model_repository
        self._column_mapping_repository = column_mapping_repository

    async def register(
        self,
        *,
        name: str,
        version: str,
        task_type: TaskType,
        description: str | None,
    ) -> Model:
        """Register a new model, rejecting duplicate (name, version) pairs."""
        raise NotImplementedError

    async def get(self, model_id: UUID) -> Model:
        """Return a model by id or raise if it does not exist."""
        raise NotImplementedError

    async def list(self, *, page: PageParams) -> Page[Model]:
        """Return a page of registered models."""
        raise NotImplementedError

    async def set_column_mapping(self, mapping: ColumnMapping) -> ColumnMapping:
        """Create or replace a model's column mapping."""
        raise NotImplementedError
