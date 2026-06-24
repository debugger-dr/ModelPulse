"""Inference-ingestion API schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from modelpulse.app.core.constants import MAX_INFERENCE_BATCH_SIZE

FeatureValue = float | int | str | bool | None
PredictionValue = float | int | str


class InferenceRecordCreate(BaseModel):
    """A single inference observation submitted by a model producer."""

    request_id: str = Field(min_length=1, max_length=255)
    features: dict[str, FeatureValue]
    prediction: PredictionValue
    predicted_at: datetime


class InferenceBatchCreate(BaseModel):
    """A batch of inference observations."""

    records: list[InferenceRecordCreate] = Field(
        min_length=1,
        max_length=MAX_INFERENCE_BATCH_SIZE,
    )


class GroundTruthRecordCreate(BaseModel):
    """A delayed ground-truth label keyed by request id."""

    request_id: str = Field(min_length=1, max_length=255)
    actual: PredictionValue


class GroundTruthBatchCreate(BaseModel):
    """A batch of ground-truth labels."""

    records: list[GroundTruthRecordCreate] = Field(
        min_length=1,
        max_length=MAX_INFERENCE_BATCH_SIZE,
    )


class IngestionResult(BaseModel):
    """Response body summarising an ingestion request."""

    accepted: int
