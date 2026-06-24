"""Slack notification provider.

Posts to a Slack incoming-webhook URL supplied per channel. Knows only how to deliver to
Slack; it has no awareness of alerts or rules.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Final

from modelpulse.app.core.enums import NotificationChannelType
from modelpulse.app.core.interfaces.notifier import NotificationMessage, NotificationResult

_TIMEOUT_SECONDS: Final[float] = 10.0
_HTTP_OK_MIN: Final[int] = 200
_HTTP_OK_MAX: Final[int] = 300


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
        payload = json.dumps({"text": f"*{message.title}*\n{message.body}"}).encode()
        request = urllib.request.Request(
            webhook_url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=_TIMEOUT_SECONDS) as response:
                status = int(response.status)
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            return NotificationResult(delivered=False, detail=str(exc))
        delivered = _HTTP_OK_MIN <= status < _HTTP_OK_MAX
        return NotificationResult(delivered=delivered, detail=f"http_status={status}")
