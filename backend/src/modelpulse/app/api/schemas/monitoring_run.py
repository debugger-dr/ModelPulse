"""Monitoring-run API schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from modelpulse.app.core.enums import ReportType, RunStatus, RunType


class MonitoringRunCreate(BaseModel):
    """Request body to trigger a manual monitoring run."""

    window_start: datetime
    window_end: datetime
    reference_dataset_id: UUID | None = None
    report_types: list[ReportType] = Field(default_factory=lambda: [ReportType.DATA_DRIFT])


class MonitoringRunRead(BaseModel):
    """Response body describing a monitoring run."""

    id: UUID
    model_id: UUID
    run_type: RunType
    status: RunStatus
    window_start: datetime
    window_end: datetime
    report_types: list[ReportType]
    started_at: datetime | None
    finished_at: datetime | None
    error_message: str | None
