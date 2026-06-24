"""Compile-time invariants.

Values here are intrinsic to the platform and never change per environment. Anything
that varies by deployment belongs in :mod:`modelpulse.app.core.config` instead.
"""

from __future__ import annotations

from typing import Final

API_V1_PREFIX: Final[str] = "/api/v1"
METRICS_PATH: Final[str] = "/metrics"
HEALTH_PATH: Final[str] = "/health"
READINESS_PATH: Final[str] = "/ready"

REQUEST_ID_HEADER: Final[str] = "X-Request-ID"
API_KEY_HEADER: Final[str] = "X-API-Key"

DEFAULT_PAGE_LIMIT: Final[int] = 50
MIN_PAGE_LIMIT: Final[int] = 1
MAX_PAGE_LIMIT: Final[int] = 500

MAX_INFERENCE_BATCH_SIZE: Final[int] = 10_000

DEFAULT_DRIFT_STATTEST_THRESHOLD: Final[float] = 0.05
DEFAULT_DATASET_DRIFT_SHARE_THRESHOLD: Final[float] = 0.5

JWT_ALGORITHM: Final[str] = "HS256"
JWT_TYPE: Final[str] = "Bearer"

PROMETHEUS_NAMESPACE: Final[str] = "modelpulse"
