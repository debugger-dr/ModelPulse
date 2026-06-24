"""Prediction drift monitor.

Measures drift in the model's output distribution between the reference and current
windows, using PSI, Jensen-Shannon and Wasserstein distance for numeric predictions and
category-frequency PSI for categorical predictions.
"""

from __future__ import annotations

from typing import Final

import pandas as pd

from modelpulse.app.core.enums import MonitorType
from modelpulse.app.domains.monitoring.contracts.monitoring_context import MonitoringContext
from modelpulse.app.infrastructure.monitoring.monitors.base import (
    PSI_DRIFT_THRESHOLD,
    BaseMonitor,
    MonitorEvaluation,
    MonitorSkipped,
    severity_from_psi,
)
from modelpulse.app.infrastructure.monitoring.statistics.distribution import (
    categorical_psi,
    jensen_shannon_distance,
    population_stability_index,
    wasserstein_distance,
)

_MAX_DISCRETE_CARDINALITY: Final[int] = 20


class PredictionDriftMonitor(BaseMonitor):
    """Detect drift in the distribution of model predictions."""

    @property
    def name(self) -> str:
        """Stable monitor name."""
        return "prediction_drift_monitor"

    @property
    def monitor_type(self) -> MonitorType:
        """Monitor category."""
        return MonitorType.PREDICTION_DRIFT

    def _evaluate(
        self,
        context: MonitoringContext,
        reference: pd.DataFrame,
        current: pd.DataFrame,
    ) -> MonitorEvaluation:
        column = context.columns.prediction
        if not column or column not in reference.columns or column not in current.columns:
            raise MonitorSkipped("prediction column is not available")

        ref_series = reference[column].dropna()
        cur_series = current[column].dropna()

        is_continuous = (
            pd.api.types.is_numeric_dtype(ref_series)
            and ref_series.nunique() > _MAX_DISCRETE_CARDINALITY
        )
        if is_continuous:
            ref_values = ref_series.tolist()
            cur_values = cur_series.tolist()
            psi = population_stability_index(ref_values, cur_values)
            metrics: dict[str, float] = {
                "prediction_psi": psi,
                "prediction_jensen_shannon": jensen_shannon_distance(ref_values, cur_values),
                "prediction_wasserstein": wasserstein_distance(ref_values, cur_values),
            }
        else:
            psi = categorical_psi(ref_series.tolist(), cur_series.tolist())
            metrics = {"prediction_psi": psi}

        return MonitorEvaluation(
            metrics=metrics,
            drift_detected=psi >= PSI_DRIFT_THRESHOLD,
            severity=severity_from_psi(psi),
        )
