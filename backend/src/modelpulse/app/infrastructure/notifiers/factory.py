"""Notifier registry factory.

Builds the mapping of channel type to notification provider injected into the notification
service. Adding a channel is a one-line change here; the notification service never changes.
"""

from __future__ import annotations

from modelpulse.app.core.enums import NotificationChannelType
from modelpulse.app.core.interfaces.notifier import Notifier
from modelpulse.app.infrastructure.notifiers.email_notifier import EmailNotifier
from modelpulse.app.infrastructure.notifiers.slack_notifier import SlackNotifier
from modelpulse.app.infrastructure.notifiers.webhook_notifier import WebhookNotifier


def build_notifiers() -> dict[NotificationChannelType, Notifier]:
    """Construct the supported notification providers keyed by channel type."""
    return {
        NotificationChannelType.SLACK: SlackNotifier(),
        NotificationChannelType.EMAIL: EmailNotifier(),
        NotificationChannelType.WEBHOOK: WebhookNotifier(),
    }
