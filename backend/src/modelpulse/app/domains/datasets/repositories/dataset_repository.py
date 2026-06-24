"""Persistence port for the datasets domain."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from modelpulse.app.core.enums import DatasetType
from modelpulse.app.core.interfaces.repository import Repository
from modelpulse.app.domains.datasets.contracts.dataset import Dataset


class DatasetRepository(Repository[Dataset], Protocol):
    """Persistence operations for dataset metadata."""

    async def get_latest(self, model_id: UUID, dataset_type: DatasetType) -> Dataset | None:
        """Return the most recently registered dataset of a type for a model."""
        ...
