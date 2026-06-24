"""FastAPI application factory.

Wiring only: configure logging, install the lifespan, middleware, exception handlers,
routers and the Prometheus exposition endpoint. No business logic lives here.
"""

from __future__ import annotations

from fastapi import FastAPI, Response

from modelpulse.app.api.deps import get_prometheus_metrics
from modelpulse.app.api.error_handlers import register_exception_handlers
from modelpulse.app.api.lifespan import lifespan
from modelpulse.app.api.middleware.setup import register_middleware
from modelpulse.app.api.router import api_router
from modelpulse.app.core.config import get_settings
from modelpulse.app.core.constants import METRICS_PATH
from modelpulse.app.core.logging import configure_logging


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()
    configure_logging(settings.app.log_level, json_format=settings.app.json_logs)

    app = FastAPI(
        title=settings.app.title,
        version=settings.app.version,
        debug=settings.app.debug,
        lifespan=lifespan,
    )
    register_middleware(app, settings)
    register_exception_handlers(app)
    app.include_router(api_router)

    if settings.observability.metrics_enabled:
        _register_metrics_endpoint(app)

    return app


def _register_metrics_endpoint(app: FastAPI) -> None:
    """Mount the Prometheus exposition endpoint."""
    metrics = get_prometheus_metrics()

    @app.get(METRICS_PATH, include_in_schema=False)
    async def prometheus_metrics() -> Response:
        payload, content_type = metrics.render()
        return Response(content=payload, media_type=content_type)


app = create_app()
