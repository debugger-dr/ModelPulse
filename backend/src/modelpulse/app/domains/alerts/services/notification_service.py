"""Notification service.

Dispatches a channel-agnostic notification message over every enabled channel, selecting
the concrete provider by channel type (strategy selection). It depends only on the
:class:`Notifier` channel abstraction, so notification providers stay isolated from this
business logic and new channels are added without changing this service.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from modelpulse.app.core.enums import NotificationChannelType
from modelpulse.app.core.interfaces.notifier import (
    NotificationMessage,
    NotificationResult,
    Notifier,
)
from modelpulse.app.core.logging import get_logger
from modelpulse.app.domains.alerts.contracts.alert import NotificationChannel

logger = get_logger(__name__)


class NotificationService:
    """Deliver notifications across configured channels via channel-specific providers."""

    def __init__(self, *, notifiers: Mapping[NotificationChannelType, Notifier]) -> None:
        """Wire the service with one notifier per supported channel type."""
        self._notifiers: dict[NotificationChannelType, Notifier] = dict(notifiers)

    def notify(
        self,
        message: NotificationMessage,
        channels: Sequence[NotificationChannel],
    ) -> list[NotificationResult]:
        """Deliver the message over each enabled channel and return per-channel results."""
        results: list[NotificationResult] = []
        for channel in channels:
            if not channel.enabled:
                continue
            notifier = self._notifiers.get(channel.channel_type)
            if notifier is None:
                logger.warning("no_notifier_for_channel", extra={"channel": channel.channel_type})
                results.append(
                    NotificationResult(delivered=False, detail="no provider for channel")
                )
                continue
            results.append(notifier.send(message, config=dict(channel.config)))
        return results
