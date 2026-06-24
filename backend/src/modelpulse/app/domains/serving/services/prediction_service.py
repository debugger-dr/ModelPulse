"""Prediction service.

Orchestrates a single prediction: resolve the deployed model from the registry, run
inference through the engine port, collect the prediction (features, label, probabilities,
confidence, request metadata) into the inference store that feeds monitoring, and return
the outcome. All collaborators are injected as ports, so the service holds orchestration
only and no framework or persistence detail.
"""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from modelpulse.app.core.interfaces.inference_engine import EngineInput, InferenceEngine
from modelpulse.app.domains.ingestion.contracts.inference import InferenceRecord
from modelpulse.app.domains.ingestion.repositories.inference_repository import InferenceRepository
from modelpulse.app.domains.models.services.model_registry_service import ModelRegistryService
from modelpulse.app.domains.serving.contracts.prediction import (
    PredictionOutcome,
    PredictionRequest,
)


class PredictionService:
    """Run inference for a deployed model and collect the prediction."""

    def __init__(
        self,
        *,
        registry: ModelRegistryService,
        engine: InferenceEngine,
        inference_repository: InferenceRepository,
    ) -> None:
        """Wire the service with the registry, inference engine and inference store."""
        self._registry = registry
        self._engine = engine
        self._inference_repository = inference_repository

    async def predict(self, request: PredictionRequest) -> PredictionOutcome:
        """Resolve the model, run inference, collect the prediction and return the outcome."""
        model = await self._registry.get_serving_model(
            name=request.model_name,
            version=request.model_version,
        )
        engine_input = EngineInput(
            model_reference=model.artifact_uri or "",
            features=request.features,
        )
        prediction = self._engine.predict(engine_input)
        predicted_at = datetime.now(UTC)
        request_id = request.request_id or uuid4().hex

        await self._inference_repository.add(
            InferenceRecord(
                model_id=model.id,
                request_id=request_id,
                features=request.features,
                prediction=prediction.label,
                predicted_at=predicted_at,
                probabilities=prediction.probabilities,
                confidence=prediction.confidence,
                metadata=request.metadata,
            )
        )

        return PredictionOutcome(
            request_id=request_id,
            model_id=model.id,
            model_name=model.name,
            model_version=model.version,
            prediction=prediction.label,
            probabilities=prediction.probabilities,
            confidence=prediction.confidence,
            predicted_at=predicted_at,
        )
