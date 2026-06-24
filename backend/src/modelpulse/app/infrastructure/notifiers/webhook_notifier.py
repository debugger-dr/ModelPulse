"""Webhook implementation of the notifier port."""

from __future__ import annotations

from modelpulse.app.core.enums import NotificationChannelType
from modelpulse.app.core.interfaces.notifier import NotificationMessage, NotificationResult


class WebhookNotifier:
    """Deliver notifications by POSTing to a configured webhook URL."""

    @property
    def channel_type(self) -> NotificationChannelType:
        """The channel this notifier serves."""
        return NotificationChannelType.WEBHOOK

    def send(self, message: NotificationMessage, *, config: dict[str, str]) -> NotificationResult:
        """POST the message to the configured webhook endpoint."""
        raise NotImplementedError
