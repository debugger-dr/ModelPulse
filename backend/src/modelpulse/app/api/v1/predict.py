"""Model serving endpoint."""

from __future__ import annotations

from fastapi import APIRouter

from modelpulse.app.api.deps import PredictionServiceDep, ServicePrincipalDep
from modelpulse.app.api.schemas.prediction import PredictRequest, PredictResponse
from modelpulse.app.domains.serving.contracts.prediction import PredictionRequest

router = APIRouter(tags=["serving"])


@router.post("/predict", response_model=PredictResponse)
async def predict(
    payload: PredictRequest,
    principal: ServicePrincipalDep,
    service: PredictionServiceDep,
) -> PredictResponse:
    """Run inference for a deployed model and collect the prediction for monitoring."""
    outcome = await service.predict(
        PredictionRequest(
            model_name=payload.model_name,
            model_version=payload.model_version,
            features=payload.features,
            request_id=payload.request_id,
            metadata=payload.metadata,
        )
    )
    return PredictResponse(
        request_id=outcome.request_id,
        model_id=outcome.model_id,
        model_name=outcome.model_name,
        model_version=outcome.model_version,
        prediction=outcome.prediction,
        probabilities=dict(outcome.probabilities) if outcome.probabilities is not None else None,
        confidence=outcome.confidence,
        predicted_at=outcome.predicted_at,
    )
