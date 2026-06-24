"""Data drift monitor.

Measures distribution drift across all mapped features using PSI and Jensen-Shannon
distance, derives the share of drifted features, and augments the result with Evidently's
dataset-drift verdict when Evidently is available.
"""

from __future__ import annotations

import pandas as pd

from modelpulse.app.core.enums import MonitorType
from modelpulse.app.domains.monitoring.contracts.monitoring_context import MonitoringContext
from modelpulse.app.infrastructure.monitoring.evidently_report import (
    dataset_drift_flag,
    run_data_drift_report,
)
from modelpulse.app.infrastructure.monitoring.monitors.base import (
    PSI_DRIFT_THRESHOLD,
    BaseMonitor,
    MonitorEvaluation,
    severity_from_share,
)
from modelpulse.app.infrastructure.monitoring.statistics.distribution import (
    categorical_psi,
    jensen_shannon_distance,
    population_stability_index,
)


class DataDriftMonitor(BaseMonitor):
    """Detect feature distribution drift across the full feature set."""

    @property
    def name(self) -> str:
        """Stable monitor name."""
        return "data_drift_monitor"

    @property
    def monitor_type(self) -> MonitorType:
        """Monitor category."""
        return MonitorType.DATA_DRIFT

    def _evaluate(
        self,
        context: MonitoringContext,
        reference: pd.DataFrame,
        current: pd.DataFrame,
    ) -> MonitorEvaluation:
        feature_metrics: dict[str, dict[str, float]] = {}
        psi_values: list[float] = []
        drifted = 0

        for feature in context.columns.numerical:
            if not _present(feature, reference, current):
                continue
            ref_values = reference[feature].dropna().tolist()
            cur_values = current[feature].dropna().tolist()
            psi = population_stability_index(ref_values, cur_values)
            feature_metrics[feature] = {
                "psi": psi,
                "jensen_shannon": jensen_shannon_distance(ref_values, cur_values),
            }
            psi_values.append(psi)
            drifted += int(psi >= PSI_DRIFT_THRESHOLD)

        for feature in context.columns.categorical:
            if not _present(feature, reference, current):
                continue
            psi = categorical_psi(
                reference[feature].dropna().tolist(), current[feature].dropna().tolist()
            )
            feature_metrics[feature] = {"psi": psi}
            psi_values.append(psi)
            drifted += int(psi >= PSI_DRIFT_THRESHOLD)

        total = len(psi_values)
        share = drifted / total if total else 0.0
        metrics: dict[str, float] = {
            "n_features": float(total),
            "n_drifted_features": float(drifted),
            "drift_share": share,
            "mean_psi": sum(psi_values) / total if total else 0.0,
        }
        evidently_flag = dataset_drift_flag(
            run_data_drift_report(reference, current, context.columns)
        )
        if evidently_flag is not None:
            metrics["evidently_dataset_drift"] = evidently_flag

        return MonitorEvaluation(
            metrics=metrics,
            drift_detected=share >= context.drift_share_threshold,
            severity=severity_from_share(share),
            feature_metrics=feature_metrics,
        )


def _present(feature: str, reference: pd.DataFrame, current: pd.DataFrame) -> bool:
    """Return whether a feature column exists in both datasets."""
    return feature in reference.columns and feature in current.columns
