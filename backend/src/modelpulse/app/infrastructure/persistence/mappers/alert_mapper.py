"""Translation between alert ORM rows and domain contracts."""

from __future__ import annotations

from modelpulse.app.domains.alerts.contracts.alert import Alert
from modelpulse.app.infrastructure.persistence.orm.alert import AlertORM


def to_domain(row: AlertORM) -> Alert:
    """Map a persisted alert row to its domain contract."""
    return Alert(
        id=row.id,
        model_id=row.model_id,
        run_id=row.run_id,
        alert_type=row.alert_type,
        rule_name=row.rule_name,
        monitor_name=row.monitor_name,
        metric_name=row.metric_name,
        metric_value=row.metric_value,
        threshold=row.threshold,
        severity=row.severity,
        status=row.status,
        message=row.message,
        triggered_at=row.triggered_at,
        resolved_at=row.resolved_at,
    )


def to_orm(alert: Alert) -> AlertORM:
    """Map a domain alert to a persistable ORM row."""
    return AlertORM(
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
