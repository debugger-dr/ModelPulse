"""Alert service.

Owns the alert lifecycle: turning rule triggers into persisted alerts and dispatching their
notifications, and acknowledging, resolving and listing existing alerts. Notification
delivery is delegated to the notification service and run off the event loop so blocking
provider I/O never stalls the caller.
"""

from __future__ import annotations

import asyncio
from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID, uuid4

from modelpulse.app.core.enums import AlertStatus
from modelpulse.app.core.interfaces.notifier import NotificationMessage
from modelpulse.app.domains.alerts.contracts.alert import Alert, AlertTrigger
from modelpulse.app.domains.alerts.repositories.alert_repository import AlertRepository
from modelpulse.app.domains.alerts.repositories.notification_channel_repository import (
    NotificationChannelRepository,
)
from modelpulse.app.domains.alerts.services.notification_service import NotificationService


class AlertService:
    """Persist, dispatch and transition alerts."""

    def __init__(
        self,
        *,
        alert_repository: AlertRepository,
        channel_repository: NotificationChannelRepository,
        notification_service: NotificationService,
    ) -> None:
        """Wire the service with repositories and the notification service."""
        self._alert_repository = alert_repository
        self._channel_repository = channel_repository
        self._notification_service = notification_service

    async def raise_from_triggers(
        self,
        *,
        model_id: UUID,
        run_id: UUID | None,
        triggers: Sequence[AlertTrigger],
    ) -> list[Alert]:
        """Persist an alert per trigger and dispatch notifications to enabled channels."""
        if not triggers:
            return []
        channels = list(await self._channel_repository.list_enabled())
        raised: list[Alert] = []
        for trigger in triggers:
            alert = await self._alert_repository.add(self._to_alert(model_id, run_id, trigger))
            await asyncio.to_thread(
                self._notification_service.notify,
                self._to_message(model_id, trigger),
                channels,
            )
            raised.append(alert)
        return raised

    async def acknowledge(self, alert_id: UUID) -> Alert:
        """Transition an alert to acknowledged."""
        return await self._alert_repository.set_status(alert_id, AlertStatus.ACKNOWLEDGED)

    async def resolve(self, alert_id: UUID) -> Alert:
        """Transition an alert to resolved."""
        return await self._alert_repository.set_status(alert_id, AlertStatus.RESOLVED)

    async def list_by_status(self, model_id: UUID, status: AlertStatus) -> Sequence[Alert]:
        """Return a model's alerts filtered by status."""
        return await self._alert_repository.list_by_status(model_id, status)

    @staticmethod
    def _to_alert(model_id: UUID, run_id: UUID | None, trigger: AlertTrigger) -> Alert:
        """Build a new active alert from a rule trigger."""
        return Alert(
            id=uuid4(),
            model_id=model_id,
            run_id=run_id,
            alert_type=trigger.alert_type,
            rule_name=trigger.rule_name,
            monitor_name=trigger.monitor_name,
            metric_name=trigger.metric_name,
            metric_value=trigger.metric_value,
            threshold=trigger.threshold,
            severity=trigger.severity,
            status=AlertStatus.ACTIVE,
            message=trigger.message,
            triggered_at=datetime.now(UTC),
            resolved_at=None,
        )

    @staticmethod
    def _to_message(model_id: UUID, trigger: AlertTrigger) -> NotificationMessage:
        """Build a channel-agnostic notification message from a trigger."""
        return NotificationMessage(
            title=f"[{trigger.severity.value}] {trigger.alert_type.value}",
            body=trigger.message,
            severity=trigger.severity,
            context={
                "model_id": str(model_id),
                "monitor": trigger.monitor_name,
                "metric": trigger.metric_name,
                "value": f"{trigger.metric_value:.4f}",
                "threshold": f"{trigger.threshold:.4f}",
            },
        )
