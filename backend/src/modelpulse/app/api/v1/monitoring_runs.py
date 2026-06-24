"""Monitoring-run endpoints (handlers wired to use cases in Phase 1)."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from modelpulse.app.api.deps import CurrentUserDep, SessionDep
from modelpulse.app.api.schemas.common import PageQuery, Paginated
from modelpulse.app.api.schemas.monitoring_run import MonitoringRunCreate, MonitoringRunRead

router = APIRouter(tags=["monitoring"])


@router.post(
    "/models/{model_id}/monitoring-runs",
    response_model=MonitoringRunRead,
    status_code=status.HTTP_202_ACCEPTED,
)
async def trigger_monitoring_run(
    model_id: UUID,
    payload: MonitoringRunCreate,
    session: SessionDep,
    user: CurrentUserDep,
) -> MonitoringRunRead:
    """Trigger an on-demand monitoring run for a model and window."""
    raise NotImplementedError


@router.get(
    "/models/{model_id}/monitoring-runs",
    response_model=Paginated[MonitoringRunRead],
)
async def list_monitoring_runs(
    model_id: UUID,
    page: Annotated[PageQuery, Depends()],
    session: SessionDep,
    user: CurrentUserDep,
) -> Paginated[MonitoringRunRead]:
    """Return a page of monitoring runs for a model."""
    raise NotImplementedError


@router.get("/monitoring-runs/{run_id}", response_model=MonitoringRunRead)
async def get_monitoring_run(
    run_id: UUID,
    session: SessionDep,
    user: CurrentUserDep,
) -> MonitoringRunRead:
    """Return a single monitoring run."""
    raise NotImplementedError
