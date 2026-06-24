"""Rule: drift threshold exceeded."""

from __future__ import annotations

from collections.abc import Sequence

from modelpulse.app.core.constants import DEFAULT_DATASET_DRIFT_SHARE_THRESHOLD
from modelpulse.app.core.enums import AlertType, MonitorType
from modelpulse.app.domains.alerts.contracts.alert import AlertTrigger
from modelpulse.app.domains.alerts.rules.severity import to_alert_severity
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult

_DRIFT_MONITORS = (MonitorType.DATA_DRIFT, MonitorType.PREDICTION_DRIFT)
_PRIMARY_METRIC: dict[MonitorType, str] = {
    MonitorType.DATA_DRIFT: "drift_share",
    MonitorType.PREDICTION_DRIFT: "prediction_psi",
}


class DriftThresholdRule:
    """Raise an alert when a drift monitor reports drift above the configured threshold."""

    def __init__(self, *, threshold: float = DEFAULT_DATASET_DRIFT_SHARE_THRESHOLD) -> None:
        """Wire the rule with the drift threshold it enforces."""
        self._threshold = threshold

    @property
    def name(self) -> str:
        """Stable rule name."""
        return "drift_threshold_rule"

    def evaluate(self, results: Sequence[MonitoringResult]) -> Sequence[AlertTrigger]:
        """Trigger for each drift monitor that detected drift."""
        triggers: list[AlertTrigger] = []
        for result in results:
            if result.monitor_type not in _DRIFT_MONITORS or not result.drift_detected:
                continue
            metric_name = _PRIMARY_METRIC[result.monitor_type]
            value = result.metrics.get(metric_name, 0.0)
            triggers.append(
                AlertTrigger(
                    alert_type=AlertType.DRIFT_THRESHOLD_EXCEEDED,
                    rule_name=self.name,
                    monitor_name=result.monitor_name,
                    metric_name=metric_name,
                    metric_value=value,
                    threshold=self._threshold,
                    severity=to_alert_severity(result.severity),
                    message=(
                        f"{result.monitor_name} detected drift: "
                        f"{metric_name}={value:.4f} (threshold {self._threshold:.4f})"
                    ),
                )
            )
        return triggers
