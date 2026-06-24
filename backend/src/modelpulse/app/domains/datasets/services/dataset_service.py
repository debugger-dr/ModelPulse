"""Datasets service."""

from __future__ import annotations

from uuid import UUID

from modelpulse.app.core.enums import ArtifactKind, DatasetType
from modelpulse.app.core.interfaces.artifact_store import ArtifactStore
from modelpulse.app.domains.datasets.contracts.dataset import Dataset
from modelpulse.app.domains.datasets.repositories.dataset_repository import DatasetRepository


class DatasetService:
    """Register reference datasets and resolve them for monitoring."""

    def __init__(
        self,
        *,
        dataset_repository: DatasetRepository,
        artifact_store: ArtifactStore,
    ) -> None:
        """Wire the service with its repository and the artifact store."""
        self._dataset_repository = dataset_repository
        self._artifact_store = artifact_store

    async def register_reference(
        self,
        *,
        model_id: UUID,
        payload: bytes,
        kind: ArtifactKind = ArtifactKind.DATASET,
    ) -> Dataset:
        """Store a reference dataset and persist its metadata."""
        raise NotImplementedError

    async def get_active_reference(self, model_id: UUID) -> Dataset:
        """Return the current reference dataset for a model or raise if none exists."""
        raise NotImplementedError

    async def _resolve_type(self, dataset_type: DatasetType) -> DatasetType:
        """Resolve and validate a requested dataset type."""
        raise NotImplementedError
