"""Model registry service.

Owns the serving-facing view of the registry: recording a deployment against a registered
model and resolving a model that is ready to serve predictions. Registration of the model
record itself is handled by :class:`ModelService`; this service does not duplicate it.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from datetime import UTC, datetime
from typing import Any

from modelpulse.app.core.enums import ModelStatus
from modelpulse.app.core.exceptions import ModelNotDeployedError, NotFoundError
from modelpulse.app.domains.models.contracts.model import Model
from modelpulse.app.domains.models.repositories.model_repository import ModelRepository


class ModelRegistryService:
    """Track deployments and resolve models for serving."""

    def __init__(self, *, model_repository: ModelRepository) -> None:
        """Wire the service with the model repository."""
        self._model_repository = model_repository

    async def record_deployment(
        self,
        *,
        name: str,
        version: str,
        artifact_uri: str,
        metadata: Mapping[str, Any] | None = None,
    ) -> Model:
        """Mark a registered model as deployed and servable from an artifact."""
        model = await self._require_model(name, version)
        deployed = replace(
            model,
            status=ModelStatus.ACTIVE,
            artifact_uri=artifact_uri,
            metadata=dict(metadata) if metadata is not None else model.metadata,
            deployed_at=datetime.now(UTC),
        )
        return await self._model_repository.update(deployed)

    async def get_serving_model(self, *, name: str, version: str) -> Model:
        """Return a model that is active and has a servable artifact, or raise."""
        model = await self._require_model(name, version)
        if model.status is not ModelStatus.ACTIVE:
            raise ModelNotDeployedError(
                "model is not active",
                details={"name": name, "version": version, "status": model.status},
            )
        if not model.artifact_uri:
            raise ModelNotDeployedError(
                "model has no deployed artifact",
                details={"name": name, "version": version},
            )
        return model

    async def _require_model(self, name: str, version: str) -> Model:
        """Return the model for a (name, version) pair or raise if absent."""
        model = await self._model_repository.get_by_name_version(name, version)
        if model is None:
            raise NotFoundError("model not found", details={"name": name, "version": version})
        return model
