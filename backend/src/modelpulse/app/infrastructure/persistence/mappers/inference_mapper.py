"""Translation between inference domain records and ORM rows."""

from __future__ import annotations

from modelpulse.app.domains.ingestion.contracts.inference import InferenceRecord
from modelpulse.app.infrastructure.persistence.orm.inference_log import InferenceLogORM


def to_orm(record: InferenceRecord) -> InferenceLogORM:
    """Map an inference record to a persistable ORM row."""
    return InferenceLogORM(
        model_id=record.model_id,
        request_id=record.request_id,
        features=dict(record.features),
        prediction=record.prediction,
        probabilities=dict(record.probabilities) if record.probabilities is not None else None,
        confidence=record.confidence,
        request_metadata=dict(record.metadata),
        predicted_at=record.predicted_at,
    )
