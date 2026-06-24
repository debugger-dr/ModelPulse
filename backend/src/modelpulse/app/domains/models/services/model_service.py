"""Model-registry service."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from modelpulse.app.core.enums import ModelStatus, TaskType
from modelpulse.app.core.exceptions import ConflictError, NotFoundError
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
        description: str | None = None,
        metadata: Mapping[str, Any] | None = None,
        artifact_uri: str | None = None,
    ) -> Model:
        """Register a new model, rejecting duplicate (name, version) pairs."""
        existing = await self._model_repository.get_by_name_version(name, version)
        if existing is not None:
            raise ConflictError(
                "model already registered",
                details={"name": name, "version": version},
            )
        now = datetime.now(UTC)
        model = Model(
            id=uuid4(),
            name=name,
            version=version,
            task_type=task_type,
            status=ModelStatus.ACTIVE,
            description=description,
            metadata=dict(metadata or {}),
            artifact_uri=artifact_uri,
            deployed_at=None,
            created_at=now,
            updated_at=now,
        )
        return await self._model_repository.add(model)

    async def get(self, model_id: UUID) -> Model:
        """Return a model by id or raise if it does not exist."""
        model = await self._model_repository.get(model_id)
        if model is None:
            raise NotFoundError("model not found", details={"model_id": str(model_id)})
        return model

    async def list(self, *, page: PageParams) -> Page[Model]:
        """Return a page of registered models."""
        return await self._model_repository.list(page=page)

    async def set_column_mapping(self, mapping: ColumnMapping) -> ColumnMapping:
        """Create or replace a model's column mapping."""
        return await self._column_mapping_repository.upsert(mapping)
