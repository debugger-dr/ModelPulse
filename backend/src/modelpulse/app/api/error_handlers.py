"""Centralised mapping of errors to HTTP responses.

This module is the single place where errors meet HTTP. Domain errors map by their stable
:class:`ErrorCode`; framework validation and HTTP errors and any unhandled exception are
rendered through the same uniform :class:`ErrorResponse` envelope. No layer below ``api``
references status codes.
"""

from __future__ import annotations

from typing import cast

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from modelpulse.app.api.schemas.common import ErrorResponse
from modelpulse.app.core.constants import REQUEST_ID_HEADER
from modelpulse.app.core.enums import ErrorCode
from modelpulse.app.core.exceptions import ModelPulseError
from modelpulse.app.core.logging import get_logger

logger = get_logger(__name__)

_STATUS_BY_CODE: dict[ErrorCode, int] = {
    ErrorCode.VALIDATION_ERROR: status.HTTP_422_UNPROCESSABLE_ENTITY,
    ErrorCode.NOT_FOUND: status.HTTP_404_NOT_FOUND,
    ErrorCode.CONFLICT: status.HTTP_409_CONFLICT,
    ErrorCode.UNAUTHORIZED: status.HTTP_401_UNAUTHORIZED,
    ErrorCode.FORBIDDEN: status.HTTP_403_FORBIDDEN,
    ErrorCode.MONITORING_FAILED: status.HTTP_500_INTERNAL_SERVER_ERROR,
    ErrorCode.DRIFT_ANALYSIS_FAILED: status.HTTP_500_INTERNAL_SERVER_ERROR,
    ErrorCode.INFERENCE_FAILED: status.HTTP_500_INTERNAL_SERVER_ERROR,
    ErrorCode.MODEL_NOT_DEPLOYED: status.HTTP_409_CONFLICT,
    ErrorCode.ARTIFACT_STORE_ERROR: status.HTTP_502_BAD_GATEWAY,
    ErrorCode.NOTIFICATION_FAILED: status.HTTP_502_BAD_GATEWAY,
    ErrorCode.INTERNAL_ERROR: status.HTTP_500_INTERNAL_SERVER_ERROR,
}

_ERROR_CODE_BY_STATUS: dict[int, ErrorCode] = {
    status.HTTP_400_BAD_REQUEST: ErrorCode.VALIDATION_ERROR,
    status.HTTP_401_UNAUTHORIZED: ErrorCode.UNAUTHORIZED,
    status.HTTP_403_FORBIDDEN: ErrorCode.FORBIDDEN,
    status.HTTP_404_NOT_FOUND: ErrorCode.NOT_FOUND,
    status.HTTP_409_CONFLICT: ErrorCode.CONFLICT,
    status.HTTP_422_UNPROCESSABLE_ENTITY: ErrorCode.VALIDATION_ERROR,
}


def _request_id(request: Request) -> str | None:
    """Resolve the request id from request state, falling back to the inbound header."""
    state_request_id = getattr(request.state, "request_id", None)
    if isinstance(state_request_id, str):
        return state_request_id
    return request.headers.get(REQUEST_ID_HEADER)


def _json_response(request: Request, http_status: int, body: ErrorResponse) -> JSONResponse:
    """Build a JSON response from an error envelope."""
    return JSONResponse(status_code=http_status, content=body.model_dump(mode="json"))


async def _handle_modelpulse_error(request: Request, exc: Exception) -> JSONResponse:
    """Render a domain error using its stable error code."""
    error = cast(ModelPulseError, exc)
    http_status = _STATUS_BY_CODE.get(error.code, status.HTTP_500_INTERNAL_SERVER_ERROR)
    body = ErrorResponse(
        error=error.code,
        message=error.message,
        details=error.details,
        request_id=_request_id(request),
    )
    return _json_response(request, http_status, body)


async def _handle_validation_error(request: Request, exc: Exception) -> JSONResponse:
    """Render a request-validation failure."""
    error = cast(RequestValidationError, exc)
    body = ErrorResponse(
        error=ErrorCode.VALIDATION_ERROR,
        message="Request validation failed",
        details={"errors": error.errors()},
        request_id=_request_id(request),
    )
    return _json_response(request, status.HTTP_422_UNPROCESSABLE_ENTITY, body)


async def _handle_http_exception(request: Request, exc: Exception) -> JSONResponse:
    """Render a framework HTTP exception through the uniform envelope."""
    error = cast(StarletteHTTPException, exc)
    code = _ERROR_CODE_BY_STATUS.get(error.status_code, ErrorCode.INTERNAL_ERROR)
    body = ErrorResponse(
        error=code,
        message=str(error.detail),
        request_id=_request_id(request),
    )
    return _json_response(request, error.status_code, body)


async def _handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    """Render any unhandled exception as a generic internal error without leaking detail."""
    logger.exception("unhandled_exception", extra={"path": request.url.path})
    body = ErrorResponse(
        error=ErrorCode.INTERNAL_ERROR,
        message="An internal error occurred",
        request_id=_request_id(request),
    )
    return _json_response(request, status.HTTP_500_INTERNAL_SERVER_ERROR, body)


def register_exception_handlers(app: FastAPI) -> None:
    """Register the platform's exception handlers on the application."""
    app.add_exception_handler(ModelPulseError, _handle_modelpulse_error)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
    app.add_exception_handler(StarletteHTTPException, _handle_http_exception)
    app.add_exception_handler(Exception, _handle_unexpected_error)
