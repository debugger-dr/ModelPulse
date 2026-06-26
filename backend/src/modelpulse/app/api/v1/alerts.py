"""Alert and alert-rule endpoints."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from modelpulse.app.api.deps import AlertServiceDep, CurrentUserDep, SessionDep
from modelpulse.app.api.schemas.alert import AlertRead, AlertRuleCreate, AlertRuleRead
from modelpulse.app.core.enums import AlertStatus
from modelpulse.app.domains.alerts.contracts.alert import Alert

router = APIRouter(tags=["alerts"])


def _to_read(alert: Alert) -> AlertRead:
    """Map a domain alert to its API representation."""
    return AlertRead(
        id=alert.id,
        model_id=alert.model_id,
        run_id=alert.run_id,
        alert_type=alert.alert_type,
        rule_name=alert.rule_name,
        monitor_name=alert.monitor_name,
        metric_name=alert.metric_name,
        metric_value=alert.metric_value,
        threshold=alert.threshold,
        severity=alert.severity,
        status=alert.status,
        message=alert.message,
        triggered_at=alert.triggered_at,
        resolved_at=alert.resolved_at,
    )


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
    """Create a persisted alert-rule configuration for a model."""
    raise NotImplementedError


@router.get("/models/{model_id}/alerts", response_model=list[AlertRead])
async def list_model_alerts(
    model_id: UUID,
    alert_status: AlertStatus,
    service: AlertServiceDep,
    user: CurrentUserDep,
) -> list[AlertRead]:
    """Return a model's alerts filtered by status."""
    alerts = await service.list_by_status(model_id, alert_status)
    return [_to_read(alert) for alert in alerts]


@router.post("/alerts/{alert_id}/acknowledge", response_model=AlertRead)
async def acknowledge_alert(
    alert_id: UUID,
    service: AlertServiceDep,
    user: CurrentUserDep,
) -> AlertRead:
    """Acknowledge an active alert."""
    return _to_read(await service.acknowledge(alert_id))


@router.post("/alerts/{alert_id}/resolve", response_model=AlertRead)
async def resolve_alert(
    alert_id: UUID,
    service: AlertServiceDep,
    user: CurrentUserDep,
) -> AlertRead:
    """Resolve an alert."""
    return _to_read(await service.resolve(alert_id))
