"""Alert evaluation service.

Evaluates a model's enabled alert rules against the metrics produced by a monitoring run
and returns the alerts that should be raised. Contains rule comparison logic only;
delivery is handled by :class:`AlertService`.
"""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID

from modelpulse.app.domains.alerts.contracts.alert import Alert
from modelpulse.app.domains.alerts.repositories.alert_rule_repository import AlertRuleRepository
from modelpulse.app.domains.monitoring.contracts.metric import MetricPoint


class AlertEvaluationService:
    """Evaluate alert rules against run metrics."""

    def __init__(self, *, alert_rule_repository: AlertRuleRepository) -> None:
        """Wire the service with the alert-rule repository."""
        self._alert_rule_repository = alert_rule_repository

    async def evaluate(
        self,
        *,
        model_id: UUID,
        run_id: UUID,
        metrics: Sequence[MetricPoint],
    ) -> Sequence[Alert]:
        """Return the alerts that breaching rules would raise for a run's metrics."""
        raise NotImplementedError
