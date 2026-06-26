"""Evaluate-alerts use case.

Runs the rule engine over a monitoring run's results and raises the resulting alerts. This
is the seam between monitoring and alerting: monitoring produces results, the rule engine
decides what is alert-worthy, and the alert service persists and dispatches.
"""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID

from modelpulse.app.domains.alerts.contracts.alert import Alert
from modelpulse.app.domains.alerts.rules.engine import RuleEngine
from modelpulse.app.domains.alerts.services.alert_service import AlertService
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult


class EvaluateAlertsUseCase:
    """Evaluate monitoring results against the rule engine and raise alerts."""

    def __init__(self, *, rule_engine: RuleEngine, alert_service: AlertService) -> None:
        """Wire the use case with the rule engine and alert service."""
        self._rule_engine = rule_engine
        self._alert_service = alert_service

    async def execute(
        self,
        *,
        model_id: UUID,
        run_id: UUID | None,
        results: Sequence[MonitoringResult],
    ) -> Sequence[Alert]:
        """Evaluate results, raise alerts for any triggers, and return them."""
        triggers = self._rule_engine.evaluate(results)
        return await self._alert_service.raise_from_triggers(
            model_id=model_id,
            run_id=run_id,
            triggers=triggers,
        )
