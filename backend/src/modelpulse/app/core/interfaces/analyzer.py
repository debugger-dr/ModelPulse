"""Drift analyzer port.

The analyzer consumes a reference and a current dataset (addressed by artifact key) and
returns a framework-agnostic report. Evidently is an implementation detail confined to
the infrastructure layer; the domain depends only on this contract and its data types.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Protocol

from modelpulse.app.core.enums import ColumnType, MetricName, ReportType


@dataclass(frozen=True, slots=True)
class ColumnSpec:
    """Column mapping describing how the analyzer should interpret the data."""

    target: str | None
    prediction: str | None
    numerical: tuple[str, ...]
    categorical: tuple[str, ...]
    datetime: str | None


@dataclass(frozen=True, slots=True)
class AnalysisRequest:
    """Inputs required to run a drift analysis over a single window."""

    reference_key: str
    current_key: str
    columns: ColumnSpec
    report_types: tuple[ReportType, ...]
    stattest_threshold: float
    dataset_drift_share_threshold: float


@dataclass(frozen=True, slots=True)
class FeatureDriftReport:
    """Per-feature drift outcome produced by the analyzer."""

    feature_name: str
    column_type: ColumnType
    stattest: str
    drift_score: float
    drift_detected: bool
    threshold: float


@dataclass(frozen=True, slots=True)
class AnalysisReport:
    """Framework-agnostic result of a drift analysis."""

    dataset_drift_detected: bool
    drift_share: float
    feature_count: int
    drifted_feature_count: int
    feature_reports: tuple[FeatureDriftReport, ...]
    metrics: Mapping[MetricName, float]
    raw_payload: Mapping[str, Any]


class DriftAnalyzer(Protocol):
    """Compute drift between a reference and a current dataset."""

    def analyze(self, request: AnalysisRequest) -> AnalysisReport:
        """Run the configured report types and return a consolidated report."""
        ...
