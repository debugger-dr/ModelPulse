"""Input passed to every monitor.

Framework-agnostic by design: it references the reference and current datasets by artifact
key and carries the column mapping and thresholds. Concrete monitors load the data through
an injected provider, so the context (and the monitor port) stay free of any data library.
"""

from __future__ import annotations

from dataclasses import dataclass

from modelpulse.app.core.constants import (
    DEFAULT_DATASET_DRIFT_SHARE_THRESHOLD,
    DEFAULT_DRIFT_STATTEST_THRESHOLD,
)
from modelpulse.app.core.interfaces.analyzer import ColumnSpec


@dataclass(frozen=True, slots=True)
class MonitoringContext:
    """Everything a monitor needs to execute over a single window."""

    reference_key: str
    current_key: str
    columns: ColumnSpec
    drift_threshold: float = DEFAULT_DRIFT_STATTEST_THRESHOLD
    drift_share_threshold: float = DEFAULT_DATASET_DRIFT_SHARE_THRESHOLD
