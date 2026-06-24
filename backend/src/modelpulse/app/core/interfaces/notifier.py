"""Notification delivery port.

Each concrete notifier (webhook, email, Slack) declares the channel type it serves. The
alerting layer selects an implementation by channel type and never imports a concrete
adapter directly.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from modelpulse.app.core.enums import AlertSeverity, NotificationChannelType


@dataclass(frozen=True, slots=True)
class NotificationMessage:
    """A channel-agnostic notification payload."""

    title: str
    body: str
    severity: AlertSeverity
    context: dict[str, str]


@dataclass(frozen=True, slots=True)
class NotificationResult:
    """Outcome of a single delivery attempt."""

    delivered: bool
    detail: str | None = None


class Notifier(Protocol):
    """Deliver a notification over a specific channel type."""

    @property
    def channel_type(self) -> NotificationChannelType:
        """The channel this notifier is responsible for."""
        ...

    def send(self, message: NotificationMessage, *, config: dict[str, str]) -> NotificationResult:
        """Deliver ``message`` using channel-specific ``config``."""
        ...
