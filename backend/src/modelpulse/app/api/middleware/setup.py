"""Middleware registration.

Centralises the order in which middleware is applied. ``RequestContextMiddleware`` is
registered last so it is the outermost layer and establishes correlation context before
any other middleware or route handler runs.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from modelpulse.app.api.middleware.request_context import RequestContextMiddleware
from modelpulse.app.core.config import Settings


def register_middleware(app: FastAPI, settings: Settings) -> None:
    """Register all application middleware on the FastAPI app."""
    if settings.cors.allow_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors.allow_origins,
            allow_credentials=settings.cors.allow_credentials,
            allow_methods=settings.cors.allow_methods,
            allow_headers=settings.cors.allow_headers,
        )
    app.add_middleware(RequestContextMiddleware)
