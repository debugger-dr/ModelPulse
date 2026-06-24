"""Request-scoped context propagated via context variables.

The request id is bound by the request-context middleware and read by the logging filter
and exception handlers, so every log line and error response can be correlated to a single
request without threading the id through call signatures.
"""

from __future__ import annotations

from contextvars import ContextVar, Token

_request_id: ContextVar[str | None] = ContextVar("modelpulse_request_id", default=None)


def get_request_id() -> str | None:
    """Return the request id bound to the current context, if any."""
    return _request_id.get()


def bind_request_id(request_id: str) -> Token[str | None]:
    """Bind a request id to the current context and return the reset token."""
    return _request_id.set(request_id)


def reset_request_id(token: Token[str | None]) -> None:
    """Restore the previous request id using the token from :func:`bind_request_id`."""
    _request_id.reset(token)
