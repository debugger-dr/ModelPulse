"""Joblib-backed reference implementation of the inference engine port.

Loads a serialized estimator from the artifact store and runs inference. This is the
default in-process adapter; deployments that keep models behind a remote model server
provide a different :class:`~modelpulse.app.core.interfaces.inference_engine.InferenceEngine`
implementation without changing any other layer.

The loaded object is expected to be a self-contained estimator or pipeline exposing the
scikit-learn ``predict`` (and optionally ``predict_proba``) interface.

SECURITY: ``joblib.load`` deserializes pickle and will execute arbitrary code embedded in
the artifact. Only artifacts written by trusted producers to the platform-owned bucket may
be loaded here; never point this engine at user-supplied storage. Production deployments
should move to a non-executable model format (ONNX / safetensors) or verify a stored
checksum before loading.
"""

from __future__ import annotations

import io
from typing import Any

import joblib
import pandas as pd

from modelpulse.app.core.exceptions import InferenceError, ModelPulseError
from modelpulse.app.core.interfaces.artifact_store import ArtifactReader
from modelpulse.app.core.interfaces.inference_engine import (
    EngineInput,
    EnginePrediction,
    PredictionLabel,
)


class JoblibInferenceEngine:
    """Run inference using a joblib-serialized estimator loaded from the artifact store."""

    def __init__(self, *, artifact_store: ArtifactReader) -> None:
        """Wire the engine with the artifact store used to load models."""
        self._artifact_store = artifact_store

    def predict(self, request: EngineInput) -> EnginePrediction:
        """Load the referenced model, score the features and return the prediction."""
        try:
            estimator = self._load(request.model_reference)
            frame = self._to_frame(estimator, request)
            label = _to_python(estimator.predict(frame)[0])
            probabilities, confidence = self._probabilities(estimator, frame)
        except ModelPulseError:
            raise
        except Exception as exc:
            raise InferenceError(
                "inference failed",
                details={"model_reference": request.model_reference},
            ) from exc
        return EnginePrediction(label=label, probabilities=probabilities, confidence=confidence)

    def _load(self, model_reference: str) -> Any:
        """Load and deserialize the estimator referenced by an artifact key."""
        payload = self._artifact_store.get(key=model_reference)
        return joblib.load(io.BytesIO(payload))

    def _to_frame(self, estimator: Any, request: EngineInput) -> pd.DataFrame:
        """Build a single-row frame ordered by the estimator's expected feature names."""
        expected = getattr(estimator, "feature_names_in_", None)
        order = list(expected) if expected is not None else sorted(request.features)
        return pd.DataFrame([[request.features.get(name) for name in order]], columns=order)

    def _probabilities(
        self,
        estimator: Any,
        frame: pd.DataFrame,
    ) -> tuple[dict[str, float] | None, float | None]:
        """Return class probabilities and the confidence score when supported."""
        if not hasattr(estimator, "predict_proba"):
            return None, None
        row = estimator.predict_proba(frame)[0]
        classes = getattr(estimator, "classes_", range(len(row)))
        probabilities = {
            str(label): float(value) for label, value in zip(classes, row, strict=False)
        }
        return probabilities, float(max(row))


def _to_python(value: object) -> PredictionLabel:
    """Convert a numpy scalar prediction to a native Python value."""
    item = value.item() if hasattr(value, "item") else value
    if isinstance(item, bool):
        return int(item)
    if isinstance(item, (int, float, str)):
        return item
    return str(item)
