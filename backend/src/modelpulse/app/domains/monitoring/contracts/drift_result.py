"""Domain drift result contracts.

These are the domain's interpretation of an analyzer report: a detector turns a raw
:class:`~modelpulse.app.core.interfaces.analyzer.AnalysisReport` into one of these
verdicts, which the orchestrator then persists.
"""

from __future__ import annotations

from dataclasses import dataclass

from modelpulse.app.core.enums import ColumnType, DriftDetectorType


@dataclass(frozen=True, slots=True)
class FeatureDrift:
    """Drift verdict for a single feature."""

    feature_name: str
    column_type: ColumnType
    stattest: str
    drift_score: float
    threshold: float
    drift_detected: bool


@dataclass(frozen=True, slots=True)
class DriftResult:
    """Outcome of a single detector applied to an analysis report."""

    detector: DriftDetectorType
    dataset_drift_detected: bool
    drift_share: float
    feature_count: int
    drifted_feature_count: int
    feature_drifts: tuple[FeatureDrift, ...]
