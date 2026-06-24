"""Rule: model accuracy degradation."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Final

from modelpulse.app.core.enums import AlertType, MonitorType
from modelpulse.app.domains.alerts.contracts.alert import AlertTrigger
from modelpulse.app.domains.alerts.rules.severity import to_alert_severity
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult

_METRIC: Final[str] = "performance_degradation"
_DEFAULT_MAX_DEGRADATION: Final[float] = 0.05


class AccuracyDegradationRule:
    """Raise an alert when concept-drift monitoring reports performance degradation."""

    def __init__(self, *, max_degradation: float = _DEFAULT_MAX_DEGRADATION) -> None:
        """Wire the rule with the maximum tolerated performance degradation."""
        self._max_degradation = max_degradation

    @property
    def name(self) -> str:
        """Stable rule name."""
        return "accuracy_degradation_rule"

    def evaluate(self, results: Sequence[MonitoringResult]) -> Sequence[AlertTrigger]:
        """Trigger when concept drift degradation exceeds the configured tolerance."""
        triggers: list[AlertTrigger] = []
        for result in results:
            if result.monitor_type is not MonitorType.CONCEPT_DRIFT:
                continue
            degradation = result.metrics.get(_METRIC, 0.0)
            if degradation < self._max_degradation:
                continue
            triggers.append(
                AlertTrigger(
                    alert_type=AlertType.ACCURACY_DEGRADATION,
                    rule_name=self.name,
                    monitor_name=result.monitor_name,
                    metric_name=_METRIC,
                    metric_value=degradation,
                    threshold=self._max_degradation,
                    severity=to_alert_severity(result.severity),
                    message=(
                        f"Performance degraded by {degradation:.4f} "
                        f"(tolerance {self._max_degradation:.4f})"
                    ),
                )
            )
        return triggers
