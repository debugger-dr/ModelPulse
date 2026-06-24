"""Feature distribution monitor.

Reports detailed per-feature distribution shift for every numerical feature using all three
distance measures (PSI, Jensen-Shannon, Wasserstein), and flags features whose distribution
has moved beyond the PSI drift threshold.
"""

from __future__ import annotations

import pandas as pd

from modelpulse.app.core.enums import MonitorType
from modelpulse.app.domains.monitoring.contracts.monitoring_context import MonitoringContext
from modelpulse.app.infrastructure.monitoring.monitors.base import (
    PSI_DRIFT_THRESHOLD,
    BaseMonitor,
    MonitorEvaluation,
    MonitorSkipped,
    severity_from_share,
)
from modelpulse.app.infrastructure.monitoring.statistics.distribution import (
    jensen_shannon_distance,
    population_stability_index,
    wasserstein_distance,
)


class FeatureDistributionMonitor(BaseMonitor):
    """Quantify per-feature distribution shift for numerical features."""

    @property
    def name(self) -> str:
        """Stable monitor name."""
        return "feature_distribution_monitor"

    @property
    def monitor_type(self) -> MonitorType:
        """Monitor category."""
        return MonitorType.FEATURE_DISTRIBUTION

    def _evaluate(
        self,
        context: MonitoringContext,
        reference: pd.DataFrame,
        current: pd.DataFrame,
    ) -> MonitorEvaluation:
        feature_metrics: dict[str, dict[str, float]] = {}
        psi_values: list[float] = []
        wasserstein_values: list[float] = []
        shifted = 0

        for feature in context.columns.numerical:
            if feature not in reference.columns or feature not in current.columns:
                continue
            ref_values = reference[feature].dropna().tolist()
            cur_values = current[feature].dropna().tolist()
            psi = population_stability_index(ref_values, cur_values)
            wasserstein = wasserstein_distance(ref_values, cur_values)
            feature_metrics[feature] = {
                "psi": psi,
                "jensen_shannon": jensen_shannon_distance(ref_values, cur_values),
                "wasserstein": wasserstein,
            }
            psi_values.append(psi)
            wasserstein_values.append(wasserstein)
            shifted += int(psi >= PSI_DRIFT_THRESHOLD)

        total = len(psi_values)
        if total == 0:
            raise MonitorSkipped("no numerical features available")

        share = shifted / total
        metrics: dict[str, float] = {
            "n_features": float(total),
            "n_shifted_features": float(shifted),
            "shift_share": share,
            "mean_psi": sum(psi_values) / total,
            "max_wasserstein": max(wasserstein_values),
        }
        return MonitorEvaluation(
            metrics=metrics,
            drift_detected=shifted > 0,
            severity=severity_from_share(share),
            feature_metrics=feature_metrics,
        )
