"""Domain contracts describing a monitoring run and its consolidated result."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from modelpulse.app.core.enums import MetricName, ReportType, RunStatus, RunTrigger, RunType
from modelpulse.app.domains.monitoring.contracts.drift_result import DriftResult


@dataclass(frozen=True, slots=True)
class MonitoringRun:
    """A single execution of monitoring over a time window for one model."""

    id: UUID
    model_id: UUID
    reference_dataset_id: UUID
    run_type: RunType
    trigger: RunTrigger
    status: RunStatus
    window_start: datetime
    window_end: datetime
    report_types: tuple[ReportType, ...]
    started_at: datetime | None
    finished_at: datetime | None
    error_message: str | None


@dataclass(frozen=True, slots=True)
class MonitoringResult:
    """Consolidated output of a completed monitoring run."""

    run_id: UUID
    model_id: UUID
    drift_results: tuple[DriftResult, ...]
    metrics: Mapping[MetricName, float]
    report_artifact_uri: str | None
