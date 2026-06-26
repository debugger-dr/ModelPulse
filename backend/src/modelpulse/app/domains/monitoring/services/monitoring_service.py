"""Monitoring service.

Creates monitoring runs (scheduled or manual) and delegates execution to the
orchestrator. Owns run lifecycle transitions and validation of run parameters.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modelpulse.app.core.enums import ReportType, RunTrigger, RunType
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult
from modelpulse.app.domains.monitoring.contracts.monitoring_run import MonitoringRun
from modelpulse.app.domains.monitoring.orchestrators.monitoring_orchestrator import (
    MonitoringOrchestrator,
)
from modelpulse.app.domains.monitoring.repositories.monitoring_run_repository import (
    MonitoringRunRepository,
)


class MonitoringService:
    """Application-facing entry point for creating and running monitoring."""

    def __init__(
        self,
        *,
        run_repository: MonitoringRunRepository,
        orchestrator: MonitoringOrchestrator,
    ) -> None:
        """Wire the service with its run repository and orchestrator."""
        self._run_repository = run_repository
        self._orchestrator = orchestrator

    async def create_run(
        self,
        *,
        model_id: UUID,
        window_start: datetime,
        window_end: datetime,
        report_types: tuple[ReportType, ...],
        run_type: RunType,
        trigger: RunTrigger,
        reference_dataset_id: UUID | None,
    ) -> MonitoringRun:
        """Create a pending monitoring run for a model and window."""
        raise NotImplementedError

    async def run(self, run_id: UUID) -> tuple[MonitoringResult, ...]:
        """Execute a pending monitoring run and return its per-monitor results."""
        raise NotImplementedError
