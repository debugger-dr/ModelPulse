"""Evaluate-alerts use case.

Standalone evaluation entry point used when alerts must be re-evaluated independently of
a monitoring run (for example after editing rules).
"""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID

from modelpulse.app.domains.alerts.services.alert_evaluation_service import AlertEvaluationService
from modelpulse.app.domains.alerts.services.alert_service import AlertService
from modelpulse.app.domains.monitoring.contracts.metric import MetricPoint


class EvaluateAlertsUseCase:
    """Evaluate alert rules against metrics and dispatch resulting alerts."""

    def __init__(
        self,
        *,
        alert_evaluation_service: AlertEvaluationService,
        alert_service: AlertService,
    ) -> None:
        """Wire the use case with the alert services."""
        self._alert_evaluation_service = alert_evaluation_service
        self._alert_service = alert_service

    async def execute(
        self,
        *,
        model_id: UUID,
        run_id: UUID,
        metrics: Sequence[MetricPoint],
    ) -> Sequence[UUID]:
        """Evaluate rules and dispatch alerts, returning the raised alert identifiers."""
        raise NotImplementedError
