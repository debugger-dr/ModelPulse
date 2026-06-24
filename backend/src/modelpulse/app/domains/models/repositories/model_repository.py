"""Persistence ports for the model-registry domain."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from modelpulse.app.core.interfaces.repository import Repository
from modelpulse.app.domains.models.contracts.model import ColumnMapping, Model


class ModelRepository(Repository[Model], Protocol):
    """Persistence operations for registered models."""

    async def get_by_name_version(self, name: str, version: str) -> Model | None:
        """Return the model matching a unique (name, version) pair, if any."""
        ...


class ColumnMappingRepository(Protocol):
    """Persistence operations for a model's column mapping."""

    async def get_for_model(self, model_id: UUID) -> ColumnMapping | None:
        """Return the column mapping for a model, if one is defined."""
        ...

    async def upsert(self, mapping: ColumnMapping) -> ColumnMapping:
        """Create or replace the column mapping for a model."""
        ...
