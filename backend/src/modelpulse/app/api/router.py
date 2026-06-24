"""Aggregates health and versioned API routers."""

from __future__ import annotations

from fastapi import APIRouter

from modelpulse.app.api.v1 import (
    alerts,
    auth,
    datasets,
    health,
    inferences,
    metrics,
    models,
    monitoring_runs,
    predict,
    reports,
)
from modelpulse.app.core.constants import API_V1_PREFIX

api_router = APIRouter()
api_router.include_router(health.router)

_v1 = APIRouter(prefix=API_V1_PREFIX)
_v1.include_router(auth.router)
_v1.include_router(models.router)
_v1.include_router(datasets.router)
_v1.include_router(predict.router)
_v1.include_router(inferences.router)
_v1.include_router(monitoring_runs.router)
_v1.include_router(reports.router)
_v1.include_router(metrics.router)
_v1.include_router(alerts.router)

api_router.include_router(_v1)
