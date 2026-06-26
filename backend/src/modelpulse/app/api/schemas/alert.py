"""Alerting API schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from modelpulse.app.core.enums import (
    AlertSeverity,
    AlertStatus,
    AlertType,
    ComparisonOperator,
    MetricName,
    NotificationChannelType,
)


class AlertRuleCreate(BaseModel):
    """Request body to create an alert rule for a model."""

    metric_name: MetricName
    operator: ComparisonOperator
    threshold: float
    severity: AlertSeverity = AlertSeverity.WARNING
    channel_ids: list[UUID] = Field(default_factory=list)


class AlertRuleRead(BaseModel):
    """Response body describing an alert rule."""

    id: UUID
    model_id: UUID
    metric_name: MetricName
    operator: ComparisonOperator
    threshold: float
    severity: AlertSeverity
    enabled: bool
    channel_ids: list[UUID]


class AlertRead(BaseModel):
    """Response body describing a raised alert."""

    id: UUID
    model_id: UUID
    run_id: UUID | None
    alert_type: AlertType
    rule_name: str
    monitor_name: str
    metric_name: str
    metric_value: float
    threshold: float
    severity: AlertSeverity
    status: AlertStatus
    message: str
    triggered_at: datetime
    resolved_at: datetime | None


class NotificationChannelCreate(BaseModel):
    """Request body to register a notification channel."""

    channel_type: NotificationChannelType
    config: dict[str, str]
    enabled: bool = True
