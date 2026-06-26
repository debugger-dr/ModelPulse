"""Generic webhook notification provider.

POSTs a JSON document to an arbitrary webhook URL supplied per channel. Knows only how to
deliver an HTTP payload; it has no awareness of alerts or rules.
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
        payload = json.dumps(
            {
                "title": message.title,
                "body": message.body,
                "severity": message.severity.value,
                "context": dict(message.context),
            }
        ).encode()
        request = urllib.request.Request(
            url,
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
