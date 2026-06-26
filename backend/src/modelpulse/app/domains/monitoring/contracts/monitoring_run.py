"""Domain contract describing a monitoring run."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from modelpulse.app.core.enums import ReportType, RunStatus, RunTrigger, RunType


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
