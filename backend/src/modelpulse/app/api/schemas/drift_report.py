"""Drift-report API schemas."""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel

from modelpulse.app.core.enums import ColumnType, DriftDetectorType


class FeatureDriftRead(BaseModel):
    """Per-feature drift outcome."""

    feature_name: str
    column_type: ColumnType
    stattest: str
    drift_score: float
    threshold: float
    drift_detected: bool


class DriftReportRead(BaseModel):
    """Response body describing a detector's result for a run."""

    run_id: UUID
    detector: DriftDetectorType
    dataset_drift_detected: bool
    drift_share: float
    feature_count: int
    drifted_feature_count: int
    features: list[FeatureDriftRead]
    report_artifact_uri: str | None
