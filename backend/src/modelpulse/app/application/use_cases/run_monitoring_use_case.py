"""Run-monitoring use case.

Orchestrates the full cross-domain flow triggered by Airflow or the API: create and
execute a monitoring run, evaluate its results with the rule engine, and raise alerts.
"""

from __future__ import annotations

from modelpulse.app.application.dto.commands import MonitoringOutcome, RunMonitoringCommand
from modelpulse.app.domains.alerts.rules.engine import RuleEngine
from modelpulse.app.domains.alerts.services.alert_service import AlertService
from modelpulse.app.domains.monitoring.services.monitoring_service import MonitoringService


class RunMonitoringUseCase:
    """Coordinate monitoring execution and alerting for a single run."""

    def __init__(
        self,
        *,
        monitoring_service: MonitoringService,
        rule_engine: RuleEngine,
        alert_service: AlertService,
    ) -> None:
        """Wire the use case with the services it coordinates."""
        self._monitoring_service = monitoring_service
        self._rule_engine = rule_engine
        self._alert_service = alert_service

    async def execute(self, command: RunMonitoringCommand) -> MonitoringOutcome:
        """Run monitoring for the command and return the resulting outcome."""
        raise NotImplementedError
