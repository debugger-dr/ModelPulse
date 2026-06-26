"""Slack notification provider.

Posts to a Slack incoming-webhook URL supplied per channel. Knows only how to deliver to
Slack; it has no awareness of alerts or rules.
"""

from __future__ import annotations

from modelpulse.app.core.enums import NotificationChannelType
from modelpulse.app.core.interfaces.notifier import NotificationMessage, NotificationResult
from modelpulse.app.infrastructure.notifiers.http import post_json


class SlackNotifier:
    """Deliver notifications to Slack via an incoming webhook."""

    @property
    def channel_type(self) -> NotificationChannelType:
        """The channel this notifier serves."""
        return NotificationChannelType.SLACK

    def send(self, message: NotificationMessage, *, config: dict[str, str]) -> NotificationResult:
        """Post the message to the configured Slack webhook URL."""
        webhook_url = config.get("webhook_url")
        if not webhook_url:
            return NotificationResult(delivered=False, detail="missing webhook_url")
        return post_json(webhook_url, {"text": f"*{message.title}*\n{message.body}"})
