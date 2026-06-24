"""Application-level command objects spanning multiple domains."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from modelpulse.app.core.enums import ReportType, RunTrigger, RunType


@dataclass(frozen=True, slots=True)
class RunMonitoringCommand:
    """Request to create and execute a monitoring run end to end."""

    model_id: UUID
    window_start: datetime
    window_end: datetime
    report_types: tuple[ReportType, ...]
    run_type: RunType
    trigger: RunTrigger
    reference_dataset_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class MonitoringOutcome:
    """Summary of a completed monitoring use case for the caller."""

    run_id: UUID
    drift_detected: bool
    raised_alert_ids: Sequence[UUID]
