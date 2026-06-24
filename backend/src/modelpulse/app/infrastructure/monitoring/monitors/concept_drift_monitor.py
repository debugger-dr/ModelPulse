"""Concept drift monitor.

Concept drift is a change in the relationship between features and target, observed as a
drop in model quality. This monitor compares classification or regression performance
(prediction vs. ground truth) between the reference and current windows. It is skipped when
ground-truth labels are unavailable.
"""

from __future__ import annotations

from typing import Final

import pandas as pd

from modelpulse.app.core.enums import MonitorType
from modelpulse.app.domains.monitoring.contracts.monitoring_context import MonitoringContext
from modelpulse.app.infrastructure.monitoring.monitors.base import (
    BaseMonitor,
    MonitorEvaluation,
    MonitorSkipped,
    severity_from_share,
)
from modelpulse.app.infrastructure.monitoring.statistics.performance import (
    classification_metrics,
    regression_metrics,
)

_DEGRADATION_THRESHOLD: Final[float] = 0.05


class ConceptDriftMonitor(BaseMonitor):
    """Detect concept drift via degradation in model performance between windows."""

    @property
    def name(self) -> str:
        """Stable monitor name."""
        return "concept_drift_monitor"

    @property
    def monitor_type(self) -> MonitorType:
        """Monitor category."""
        return MonitorType.CONCEPT_DRIFT

    def _evaluate(
        self,
        context: MonitoringContext,
        reference: pd.DataFrame,
        current: pd.DataFrame,
    ) -> MonitorEvaluation:
        target = context.columns.target
        prediction = context.columns.prediction
        if not target or not prediction:
            raise MonitorSkipped("target and prediction columns are required")

        ref = _paired(reference, target, prediction)
        cur = _paired(current, target, prediction)

        if pd.api.types.is_float_dtype(ref[target]):
            ref_metrics = regression_metrics(ref[target], ref[prediction])
            cur_metrics = regression_metrics(cur[target], cur[prediction])
            baseline = ref_metrics["rmse"] or 1.0
            degradation = max(0.0, (cur_metrics["rmse"] - ref_metrics["rmse"]) / baseline)
        else:
            ref_metrics = classification_metrics(ref[target], ref[prediction])
            cur_metrics = classification_metrics(cur[target], cur[prediction])
            degradation = max(0.0, ref_metrics["accuracy"] - cur_metrics["accuracy"])

        metrics: dict[str, float] = {
            f"reference_{key}": value for key, value in ref_metrics.items()
        }
        metrics.update({f"current_{key}": value for key, value in cur_metrics.items()})
        metrics["performance_degradation"] = degradation

        return MonitorEvaluation(
            metrics=metrics,
            drift_detected=degradation > _DEGRADATION_THRESHOLD,
            severity=severity_from_share(min(degradation, 1.0)),
        )


def _paired(frame: pd.DataFrame, target: str, prediction: str) -> pd.DataFrame:
    """Return rows where both target and prediction are present, or skip if none remain."""
    for column in (target, prediction):
        if column not in frame.columns:
            raise MonitorSkipped(f"column {column} is not available")
    paired = frame[[target, prediction]].dropna()
    if paired.empty:
        raise MonitorSkipped("no labelled rows available")
    return paired
