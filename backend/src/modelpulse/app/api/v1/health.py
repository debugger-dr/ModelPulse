"""Liveness and readiness endpoints.

Liveness reports process health with no dependencies. Readiness verifies the database is
reachable and returns ``503`` when it is not, so orchestrators can gate traffic.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from modelpulse.app.api.deps import DatabaseDep
from modelpulse.app.core.constants import HEALTH_PATH, READINESS_PATH
from modelpulse.app.core.logging import get_logger

router = APIRouter(tags=["health"])
logger = get_logger(__name__)


class HealthStatus(BaseModel):
    """Health probe response body."""

    status: str


@router.get(HEALTH_PATH, response_model=HealthStatus)
async def health() -> HealthStatus:
    """Return liveness status."""
    return HealthStatus(status="ok")


@router.get(READINESS_PATH, response_model=HealthStatus)
async def readiness(database: DatabaseDep) -> HealthStatus:
    """Return readiness status, verifying database connectivity."""
    try:
        await database.check_connection()
    except Exception as exc:
        logger.warning("readiness_check_failed")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="database unavailable",
        ) from exc
    return HealthStatus(status="ready")
