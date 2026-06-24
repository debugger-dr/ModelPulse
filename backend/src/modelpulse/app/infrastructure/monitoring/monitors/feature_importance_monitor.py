"""Feature importance monitor.

Detects shift in which features drive the target. It fits a random forest on the reference
and current windows independently, compares the resulting feature-importance vectors via
total-variation distance, and flags a significant reallocation of importance. Skipped when
the target or enough numerical features are unavailable.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Final

import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from modelpulse.app.core.enums import MonitorType
from modelpulse.app.domains.monitoring.contracts.monitoring_context import MonitoringContext
from modelpulse.app.infrastructure.monitoring.monitors.base import (
    BaseMonitor,
    MonitorEvaluation,
    MonitorSkipped,
    severity_from_share,
)

_SHIFT_THRESHOLD: Final[float] = 0.25
_MIN_ROWS: Final[int] = 20
_MIN_FEATURES: Final[int] = 2
_N_ESTIMATORS: Final[int] = 50
_RANDOM_STATE: Final[int] = 0


class FeatureImportanceMonitor(BaseMonitor):
    """Detect reallocation of feature importance between windows."""

    @property
    def name(self) -> str:
        """Stable monitor name."""
        return "feature_importance_monitor"

    @property
    def monitor_type(self) -> MonitorType:
        """Monitor category."""
        return MonitorType.FEATURE_IMPORTANCE

    def _evaluate(
        self,
        context: MonitoringContext,
        reference: pd.DataFrame,
        current: pd.DataFrame,
    ) -> MonitorEvaluation:
        target = context.columns.target
        if not target or target not in reference.columns or target not in current.columns:
            raise MonitorSkipped("target column is required")

        features = [
            feature
            for feature in context.columns.numerical
            if feature in reference.columns and feature in current.columns
        ]
        if len(features) < _MIN_FEATURES:
            raise MonitorSkipped("at least two numerical features are required")

        ref = reference[[*features, target]].dropna()
        cur = current[[*features, target]].dropna()
        if len(ref) < _MIN_ROWS or len(cur) < _MIN_ROWS:
            raise MonitorSkipped("insufficient labelled rows")

        reference_importance = self._importances(ref, target, features)
        current_importance = self._importances(cur, target, features)
        shift = sum(abs(reference_importance[f] - current_importance[f]) for f in features) / 2.0

        feature_metrics: dict[str, dict[str, float]] = {
            feature: {
                "reference_importance": reference_importance[feature],
                "current_importance": current_importance[feature],
                "importance_delta": abs(
                    reference_importance[feature] - current_importance[feature]
                ),
            }
            for feature in features
        }
        metrics: dict[str, float] = {
            "importance_shift": shift,
            "n_features": float(len(features)),
        }
        return MonitorEvaluation(
            metrics=metrics,
            drift_detected=shift >= _SHIFT_THRESHOLD,
            severity=severity_from_share(min(shift, 1.0)),
            feature_metrics=feature_metrics,
        )

    def _importances(
        self,
        frame: pd.DataFrame,
        target: str,
        features: Sequence[str],
    ) -> dict[str, float]:
        """Fit a random forest and return normalized importance per feature."""
        inputs = frame[list(features)]
        labels = frame[target]
        if pd.api.types.is_float_dtype(labels):
            model = RandomForestRegressor(n_estimators=_N_ESTIMATORS, random_state=_RANDOM_STATE)
        else:
            model = RandomForestClassifier(n_estimators=_N_ESTIMATORS, random_state=_RANDOM_STATE)
        model.fit(inputs, labels)
        importances = model.feature_importances_
        return {
            feature: float(importance)
            for feature, importance in zip(features, importances, strict=False)
        }
