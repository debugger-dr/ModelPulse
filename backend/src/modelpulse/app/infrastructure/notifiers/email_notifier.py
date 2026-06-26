"""Email notification provider.

Sends notifications over SMTP using per-channel connection settings. Knows only how to
deliver email; it has no awareness of alerts or rules.
"""

from __future__ import annotations

import smtplib
from email.message import EmailMessage
from typing import Final

from modelpulse.app.core.enums import NotificationChannelType
from modelpulse.app.core.interfaces.notifier import NotificationMessage, NotificationResult

_TIMEOUT_SECONDS: Final[float] = 10.0
_DEFAULT_PORT: Final[str] = "587"


class EmailNotifier:
    """Deliver notifications over SMTP."""

    @property
    def channel_type(self) -> NotificationChannelType:
        """The channel this notifier serves."""
        return NotificationChannelType.EMAIL

    def send(self, message: NotificationMessage, *, config: dict[str, str]) -> NotificationResult:
        """Send the message as an email using the configured SMTP server."""
        try:
            host = config["host"]
            sender = config["sender"]
            recipients = config["recipients"]
        except KeyError as exc:
            return NotificationResult(delivered=False, detail=f"missing config: {exc}")

        email = EmailMessage()
        email["Subject"] = message.title
        email["From"] = sender
        email["To"] = recipients
        email.set_content(message.body)

        try:
            with smtplib.SMTP(
                host, int(config.get("port", _DEFAULT_PORT)), timeout=_TIMEOUT_SECONDS
            ) as smtp:
                if config.get("use_tls", "true").lower() == "true":
                    smtp.starttls()
                username = config.get("username")
                password = config.get("password")
                if username and password:
                    smtp.login(username, password)
                smtp.send_message(email)
        except (OSError, smtplib.SMTPException, ValueError) as exc:
            return NotificationResult(delivered=False, detail=str(exc))
        return NotificationResult(delivered=True, detail="sent")
