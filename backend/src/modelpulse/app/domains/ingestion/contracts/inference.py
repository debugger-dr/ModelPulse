"""Domain contracts for the inference-ingestion domain."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

FeatureValue = float | int | str | bool | None
PredictionValue = float | int | str


@dataclass(frozen=True, slots=True)
class InferenceRecord:
    """A single production inference observation."""

    model_id: UUID
    request_id: str
    features: Mapping[str, FeatureValue]
    prediction: PredictionValue
    predicted_at: datetime


@dataclass(frozen=True, slots=True)
class GroundTruthRecord:
    """A delayed ground-truth label joined to a prior inference by request id."""

    model_id: UUID
    request_id: str
    actual: PredictionValue
