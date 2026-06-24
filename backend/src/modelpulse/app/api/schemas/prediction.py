"""Prediction (model serving) API schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from modelpulse.app.api.schemas.inference import FeatureValue, PredictionValue


class PredictRequest(BaseModel):
    """Request body to score a single observation against a deployed model."""

    model_config = ConfigDict(protected_namespaces=())

    model_name: str = Field(min_length=1, max_length=255)
    model_version: str = Field(min_length=1, max_length=64)
    features: dict[str, FeatureValue]
    request_id: str | None = Field(default=None, max_length=255)
    metadata: dict[str, str] = Field(default_factory=dict)


class PredictResponse(BaseModel):
    """Response body describing a prediction and what was collected."""

    model_config = ConfigDict(protected_namespaces=())

    request_id: str
    model_id: UUID
    model_name: str
    model_version: str
    prediction: PredictionValue
    probabilities: dict[str, float] | None = None
    confidence: float | None = None
    predicted_at: datetime
