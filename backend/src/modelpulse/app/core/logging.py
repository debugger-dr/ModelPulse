"""Production logging configuration.

Initialised once at start-up. Emits either structured JSON (for log aggregation) or
human-readable console lines. Every record carries the current request id, injected from
the request context via :class:`RequestIdFilter`, so logs correlate to a single request.
"""

from __future__ import annotations

import json
import logging
from logging.config import dictConfig
from typing import Any

from modelpulse.app.core.context import get_request_id

_CONFIGURED = False
_REQUEST_ID_FALLBACK = "-"

_RESERVED_RECORD_KEYS = frozenset(
    {
        "args",
        "asctime",
        "created",
        "exc_info",
        "exc_text",
        "filename",
        "funcName",
        "levelname",
        "levelno",
        "lineno",
        "module",
        "msecs",
        "message",
        "msg",
        "name",
        "pathname",
        "process",
        "processName",
        "relativeCreated",
        "stack_info",
        "taskName",
        "thread",
        "threadName",
        "request_id",
    }
)


class RequestIdFilter(logging.Filter):
    """Attach the current request id to every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Set ``record.request_id`` and always allow the record through."""
        record.request_id = get_request_id() or _REQUEST_ID_FALLBACK
        return True


class JsonFormatter(logging.Formatter):
    """Render log records as single-line JSON objects, including any extra fields."""

    def format(self, record: logging.LogRecord) -> str:
        """Serialise a log record to a JSON string."""
        payload: dict[str, Any] = {
            "time": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", _REQUEST_ID_FALLBACK),
        }
        for key, value in record.__dict__.items():
            if key not in _RESERVED_RECORD_KEYS and not key.startswith("_"):
                payload[key] = value
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def configure_logging(level: str = "INFO", *, json_format: bool = True) -> None:
    """Initialise the root and server logging configuration.

    Args:
        level: Minimum log level name (for example ``"INFO"``).
        json_format: Emit structured JSON when ``True``; human-readable lines otherwise.
    """
    global _CONFIGURED
    if _CONFIGURED:
        return

    normalized_level = level.upper()
    formatter = "json" if json_format else "console"
    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "filters": {"request_id": {"()": RequestIdFilter}},
            "formatters": {
                "json": {"()": JsonFormatter},
                "console": {
                    "format": "%(levelname)-8s %(name)s [%(request_id)s] %(message)s",
                },
            },
            "handlers": {
                "default": {
                    "class": "logging.StreamHandler",
                    "formatter": formatter,
                    "filters": ["request_id"],
                },
            },
            "loggers": {
                "uvicorn": {"handlers": ["default"], "level": normalized_level, "propagate": False},
                "uvicorn.error": {
                    "handlers": ["default"],
                    "level": normalized_level,
                    "propagate": False,
                },
                "uvicorn.access": {
                    "handlers": ["default"],
                    "level": normalized_level,
                    "propagate": False,
                },
            },
            "root": {"handlers": ["default"], "level": normalized_level},
        }
    )
    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Return a module-scoped logger.

    Args:
        name: Typically ``__name__`` of the calling module.

    Returns:
        A configured :class:`logging.Logger` instance.
    """
    return logging.getLogger(name)
