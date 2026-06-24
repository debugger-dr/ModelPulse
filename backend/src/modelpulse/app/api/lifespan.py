"""Application lifespan.

Owns construction and teardown of process-wide resources. The database is created once on
start-up, stored on ``app.state`` for dependency access, and disposed on shutdown.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from modelpulse.app.core.config import get_settings
from modelpulse.app.core.logging import get_logger
from modelpulse.app.infrastructure.db.session import Database

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialise resources on start-up and release them on shutdown."""
    settings = get_settings()
    database = Database(settings)
    app.state.database = database
    logger.info("application_startup", extra={"environment": settings.app.environment})
    try:
        yield
    finally:
        await database.dispose()
        logger.info("application_shutdown")
