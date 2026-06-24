"""Email implementation of the notifier port."""

from __future__ import annotations

from modelpulse.app.core.enums import NotificationChannelType
from modelpulse.app.core.interfaces.notifier import NotificationMessage, NotificationResult


class EmailNotifier:
    """Deliver notifications over SMTP."""

    @property
    def channel_type(self) -> NotificationChannelType:
        """The channel this notifier serves."""
        return NotificationChannelType.EMAIL

    def send(self, message: NotificationMessage, *, config: dict[str, str]) -> NotificationResult:
        """Send the message as an email to the configured recipients."""
        raise NotImplementedError
