"""Rule: feature drift severity."""

from __future__ import annotations

from collections.abc import Sequence

from modelpulse.app.core.enums import AlertType, MonitorType, Severity
from modelpulse.app.domains.alerts.contracts.alert import AlertTrigger
from modelpulse.app.domains.alerts.rules.severity import severity_rank, to_alert_severity
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult

_TARGET_MONITORS = (MonitorType.DATA_DRIFT, MonitorType.FEATURE_DISTRIBUTION)
_SHARE_METRIC = "drift_share"
_ALT_SHARE_METRIC = "shift_share"


class FeatureDriftSeverityRule:
    """Raise an alert when feature-level drift reaches at least a minimum severity."""

    def __init__(self, *, min_severity: Severity = Severity.HIGH) -> None:
        """Wire the rule with the minimum monitoring severity that raises an alert."""
        self._min_severity = min_severity

    @property
    def name(self) -> str:
        """Stable rule name."""
        return "feature_drift_severity_rule"

    def evaluate(self, results: Sequence[MonitoringResult]) -> Sequence[AlertTrigger]:
        """Trigger when a feature-drift monitor's severity meets the configured floor."""
        floor = severity_rank(self._min_severity)
        triggers: list[AlertTrigger] = []
        for result in results:
            if result.monitor_type not in _TARGET_MONITORS:
                continue
            if severity_rank(result.severity) < floor:
                continue
            value = result.metrics.get(_SHARE_METRIC, result.metrics.get(_ALT_SHARE_METRIC, 0.0))
            triggers.append(
                AlertTrigger(
                    alert_type=AlertType.FEATURE_DRIFT_SEVERITY,
                    rule_name=self.name,
                    monitor_name=result.monitor_name,
                    metric_name=_SHARE_METRIC,
                    metric_value=value,
                    threshold=float(floor),
                    severity=to_alert_severity(result.severity),
                    message=(
                        f"{result.monitor_name} drift severity is {result.severity.value} "
                        f"(>= {self._min_severity.value})"
                    ),
                )
            )
        return triggers
