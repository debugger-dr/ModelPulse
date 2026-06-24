"""Alert service.

Owns the alert lifecycle: persisting raised alerts, dispatching notifications through the
appropriate notifier per channel, and acknowledging or resolving existing alerts.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from uuid import UUID

from modelpulse.app.core.enums import AlertStatus, NotificationChannelType
from modelpulse.app.core.interfaces.notifier import Notifier
from modelpulse.app.domains.alerts.contracts.alert import Alert
from modelpulse.app.domains.alerts.repositories.alert_repository import AlertRepository
from modelpulse.app.domains.alerts.repositories.notification_channel_repository import (
    NotificationChannelRepository,
)


class AlertService:
    """Persist, dispatch and transition alerts."""

    def __init__(
        self,
        *,
        alert_repository: AlertRepository,
        channel_repository: NotificationChannelRepository,
        notifiers: Mapping[NotificationChannelType, Notifier],
    ) -> None:
        """Wire the service with repositories and a notifier per channel type."""
        self._alert_repository = alert_repository
        self._channel_repository = channel_repository
        self._notifiers = notifiers

    async def raise_alerts(self, alerts: Sequence[Alert]) -> Sequence[Alert]:
        """Persist alerts and dispatch notifications for each."""
        raise NotImplementedError

    async def acknowledge(self, alert_id: UUID) -> Alert:
        """Transition an alert to acknowledged."""
        raise NotImplementedError

    async def resolve(self, alert_id: UUID) -> Alert:
        """Transition an alert to resolved."""
        raise NotImplementedError

    async def list_by_status(self, model_id: UUID, status: AlertStatus) -> Sequence[Alert]:
        """Return a model's alerts filtered by status."""
        raise NotImplementedError
