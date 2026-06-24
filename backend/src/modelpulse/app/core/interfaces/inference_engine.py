"""Inference engine port.

Abstracts how a registered model produces a prediction. ModelPulse is a monitoring
platform and does not embed a serving framework: the default adapter loads a serialized
model, but this port can equally front a remote model server. Concrete adapters live in
the infrastructure layer.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol

FeatureValue = float | int | str | bool | None
PredictionLabel = float | int | str


@dataclass(frozen=True, slots=True)
class EngineInput:
    """Inputs required to run inference for a single request."""

    model_reference: str
    features: Mapping[str, FeatureValue]


@dataclass(frozen=True, slots=True)
class EnginePrediction:
    """Framework-agnostic prediction returned by an engine."""

    label: PredictionLabel
    probabilities: Mapping[str, float] | None
    confidence: float | None


class InferenceEngine(Protocol):
    """Run inference for a registered model."""

    def predict(self, request: EngineInput) -> EnginePrediction:
        """Resolve the model referenced by the request and return its prediction."""
        ...
