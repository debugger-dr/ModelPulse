"""Shared HTTP delivery for webhook-style notification providers.

Centralises the single way the platform makes outbound notification calls, including the
scheme allowlist that mitigates SSRF from operator-supplied channel URLs.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from collections.abc import Mapping
from typing import Any, Final
from urllib.parse import urlsplit

from modelpulse.app.core.interfaces.notifier import NotificationResult

_TIMEOUT_SECONDS: Final[float] = 10.0
_HTTP_OK_MIN: Final[int] = 200
_HTTP_OK_MAX: Final[int] = 300
_ALLOWED_SCHEMES: Final[frozenset[str]] = frozenset({"http", "https"})


def post_json(url: str, payload: Mapping[str, Any]) -> NotificationResult:
    """POST a JSON payload to an ``http(s)`` URL and return a delivery result.

    Rejects any non-http(s) scheme to reduce the SSRF surface of operator-configured
    channel URLs.
    """
    if urlsplit(url).scheme not in _ALLOWED_SCHEMES:
        return NotificationResult(delivered=False, detail="unsupported url scheme")
    request = urllib.request.Request(
        url,
        data=json.dumps(dict(payload)).encode(),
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
