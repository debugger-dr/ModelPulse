"""Domain contracts for the alerting domain."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from modelpulse.app.core.enums import (
    AlertSeverity,
    AlertStatus,
    ComparisonOperator,
    MetricName,
    NotificationChannelType,
)


@dataclass(frozen=True, slots=True)
class NotificationChannel:
    """A configured delivery target for alert notifications."""

    id: UUID
    channel_type: NotificationChannelType
    config: Mapping[str, str]
    enabled: bool


@dataclass(frozen=True, slots=True)
class AlertRule:
    """A threshold rule evaluated against a model's metrics after each run."""

    id: UUID
    model_id: UUID
    metric_name: MetricName
    operator: ComparisonOperator
    threshold: float
    severity: AlertSeverity
    enabled: bool
    channel_ids: tuple[UUID, ...]


@dataclass(frozen=True, slots=True)
class Alert:
    """An alert raised when a rule's threshold was breached."""

    id: UUID
    rule_id: UUID
    model_id: UUID
    run_id: UUID
    metric_name: MetricName
    metric_value: float
    threshold: float
    severity: AlertSeverity
    status: AlertStatus
    message: str
    triggered_at: datetime
    resolved_at: datetime | None
