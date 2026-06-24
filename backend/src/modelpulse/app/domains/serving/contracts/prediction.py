"""Domain contracts for the serving domain."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

FeatureValue = float | int | str | bool | None
PredictionValue = float | int | str


@dataclass(frozen=True, slots=True)
class PredictionRequest:
    """A request to score a single observation against a deployed model."""

    model_name: str
    model_version: str
    features: Mapping[str, FeatureValue]
    request_id: str | None = None
    metadata: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class PredictionOutcome:
    """The result of a prediction, including what was collected for monitoring."""

    request_id: str
    model_id: UUID
    model_name: str
    model_version: str
    prediction: PredictionValue
    probabilities: Mapping[str, float] | None
    confidence: float | None
    predicted_at: datetime
