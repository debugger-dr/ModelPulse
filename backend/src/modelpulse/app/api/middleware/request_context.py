"""Request-context middleware.

Binds a request id (from the inbound header or freshly generated) to the request context
and to ``request.state`` so logs and error responses can be correlated, echoes it back in
the response header, and emits one structured access-log line per request.
"""

from __future__ import annotations

import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from modelpulse.app.core.constants import REQUEST_ID_HEADER
from modelpulse.app.core.context import bind_request_id, reset_request_id
from modelpulse.app.core.logging import get_logger

logger = get_logger("modelpulse.access")

_MILLISECONDS = 1000


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Establish per-request correlation context and access logging."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        """Bind the request id, time the request and log its completion."""
        request_id = request.headers.get(REQUEST_ID_HEADER) or uuid.uuid4().hex
        request.state.request_id = request_id
        token = bind_request_id(request_id)
        started_at = time.perf_counter()
        try:
            response = await call_next(request)
            duration_ms = (time.perf_counter() - started_at) * _MILLISECONDS
            response.headers[REQUEST_ID_HEADER] = request_id
            logger.info(
                "request_completed",
                extra={
                    "http_method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "duration_ms": round(duration_ms, 2),
                },
            )
            return response
        finally:
            reset_request_id(token)
