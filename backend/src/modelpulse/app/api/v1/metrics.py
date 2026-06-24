"""Metric time-series query endpoints (handlers wired to use cases in Phase 1)."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter

from modelpulse.app.api.deps import CurrentUserDep, SessionDep
from modelpulse.app.api.schemas.metric import MetricSeriesRead
from modelpulse.app.core.enums import MetricName

router = APIRouter(prefix="/models/{model_id}/metrics", tags=["metrics"])


@router.get("", response_model=list[MetricSeriesRead])
async def query_metrics(
    model_id: UUID,
    metric_name: MetricName,
    window_start: datetime,
    window_end: datetime,
    session: SessionDep,
    user: CurrentUserDep,
) -> list[MetricSeriesRead]:
    """Return time series for a metric over a window, for charting."""
    raise NotImplementedError
