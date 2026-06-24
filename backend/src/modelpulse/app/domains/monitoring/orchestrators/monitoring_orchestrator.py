"""Monitoring orchestrator.

Coordinates the pure monitoring pipeline over injected ports: resolve datasets, run the
drift analyzer, apply detectors, persist results and metrics. It contains orchestration
only and depends exclusively on ports and domain contracts.
"""

from __future__ import annotations

from uuid import UUID

from modelpulse.app.core.interfaces.analyzer import DriftAnalyzer
from modelpulse.app.domains.monitoring.contracts.monitoring_result import MonitoringResult
from modelpulse.app.domains.monitoring.detectors.concept_drift_detector import ConceptDriftDetector
from modelpulse.app.domains.monitoring.detectors.data_drift_detector import DataDriftDetector
from modelpulse.app.domains.monitoring.detectors.prediction_drift_detector import (
    PredictionDriftDetector,
)
from modelpulse.app.domains.monitoring.repositories.drift_report_repository import (
    DriftReportRepository,
)
from modelpulse.app.domains.monitoring.repositories.metric_repository import MetricRepository
from modelpulse.app.domains.monitoring.repositories.monitoring_run_repository import (
    MonitoringRunRepository,
)


class MonitoringOrchestrator:
    """Drive a single monitoring run from analysis through persistence."""

    def __init__(
        self,
        *,
        analyzer: DriftAnalyzer,
        data_drift_detector: DataDriftDetector,
        prediction_drift_detector: PredictionDriftDetector,
        concept_drift_detector: ConceptDriftDetector,
        run_repository: MonitoringRunRepository,
        report_repository: DriftReportRepository,
        metric_repository: MetricRepository,
    ) -> None:
        """Wire the orchestrator with the ports it coordinates."""
        self._analyzer = analyzer
        self._data_drift_detector = data_drift_detector
        self._prediction_drift_detector = prediction_drift_detector
        self._concept_drift_detector = concept_drift_detector
        self._run_repository = run_repository
        self._report_repository = report_repository
        self._metric_repository = metric_repository

    async def execute(self, run_id: UUID) -> MonitoringResult:
        """Execute the monitoring pipeline for a previously created run."""
        raise NotImplementedError
