"""Run-monitoring use case.

Orchestrates the full cross-domain flow triggered by Airflow or the API: create and
execute a monitoring run, evaluate alert rules against its metrics, and dispatch alerts.
"""

from __future__ import annotations

from modelpulse.app.application.dto.commands import MonitoringOutcome, RunMonitoringCommand
from modelpulse.app.domains.alerts.services.alert_evaluation_service import AlertEvaluationService
from modelpulse.app.domains.alerts.services.alert_service import AlertService
from modelpulse.app.domains.monitoring.services.monitoring_service import MonitoringService


class RunMonitoringUseCase:
    """Coordinate monitoring execution and alerting for a single run."""

    def __init__(
        self,
        *,
        monitoring_service: MonitoringService,
        alert_evaluation_service: AlertEvaluationService,
        alert_service: AlertService,
    ) -> None:
        """Wire the use case with the domain services it coordinates."""
        self._monitoring_service = monitoring_service
        self._alert_evaluation_service = alert_evaluation_service
        self._alert_service = alert_service

    async def execute(self, command: RunMonitoringCommand) -> MonitoringOutcome:
        """Run monitoring for the command and return the resulting outcome."""
        raise NotImplementedError
