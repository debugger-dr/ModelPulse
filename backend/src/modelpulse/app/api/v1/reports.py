"""Drift-report endpoints (handlers wired to use cases in Phase 1)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter

from modelpulse.app.api.deps import CurrentUserDep, SessionDep
from modelpulse.app.api.schemas.drift_report import DriftReportRead

router = APIRouter(tags=["reports"])


@router.get("/monitoring-runs/{run_id}/reports", response_model=list[DriftReportRead])
async def list_run_reports(
    run_id: UUID,
    session: SessionDep,
    user: CurrentUserDep,
) -> list[DriftReportRead]:
    """Return the drift reports produced by a monitoring run."""
    raise NotImplementedError
