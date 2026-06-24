"""Alert and alert-rule endpoints (handlers wired to use cases in Phase 5)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from modelpulse.app.api.deps import CurrentUserDep, SessionDep
from modelpulse.app.api.schemas.alert import AlertRead, AlertRuleCreate, AlertRuleRead
from modelpulse.app.core.enums import AlertStatus

router = APIRouter(tags=["alerts"])


@router.post(
    "/models/{model_id}/alert-rules",
    response_model=AlertRuleRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_alert_rule(
    model_id: UUID,
    payload: AlertRuleCreate,
    session: SessionDep,
    user: CurrentUserDep,
) -> AlertRuleRead:
    """Create an alert rule for a model."""
    raise NotImplementedError


@router.get("/models/{model_id}/alerts", response_model=list[AlertRead])
async def list_model_alerts(
    model_id: UUID,
    alert_status: AlertStatus,
    session: SessionDep,
    user: CurrentUserDep,
) -> list[AlertRead]:
    """Return a model's alerts filtered by status."""
    raise NotImplementedError


@router.post("/alerts/{alert_id}/acknowledge", response_model=AlertRead)
async def acknowledge_alert(
    alert_id: UUID,
    session: SessionDep,
    user: CurrentUserDep,
) -> AlertRead:
    """Acknowledge an active alert."""
    raise NotImplementedError


@router.post("/alerts/{alert_id}/resolve", response_model=AlertRead)
async def resolve_alert(
    alert_id: UUID,
    session: SessionDep,
    user: CurrentUserDep,
) -> AlertRead:
    """Resolve an alert."""
    raise NotImplementedError
