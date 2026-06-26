"""Generic webhook notification provider.

POSTs a JSON document to an arbitrary webhook URL supplied per channel. Knows only how to
deliver an HTTP payload; it has no awareness of alerts or rules.
"""

from __future__ import annotations

from modelpulse.app.core.enums import NotificationChannelType
from modelpulse.app.core.interfaces.notifier import NotificationMessage, NotificationResult
from modelpulse.app.infrastructure.notifiers.http import post_json


class WebhookNotifier:
    """Deliver notifications by POSTing JSON to a configured webhook URL."""

    @property
    def channel_type(self) -> NotificationChannelType:
        """The channel this notifier serves."""
        return NotificationChannelType.WEBHOOK

    def send(self, message: NotificationMessage, *, config: dict[str, str]) -> NotificationResult:
        """POST the message to the configured webhook endpoint."""
        url = config.get("url")
        if not url:
            return NotificationResult(delivered=False, detail="missing url")
        return post_json(
            url,
            {
                "title": message.title,
                "body": message.body,
                "severity": message.severity.value,
                "context": dict(message.context),
            },
        )
