"""Evidently AI adapter.

Encapsulates every interaction with Evidently in one place. Evidently is imported lazily
and all failures degrade gracefully: if the library is unavailable or its API differs from
the pinned version, the caller receives ``None`` and falls back to the statistics module.
This keeps the monitoring engine usable in any environment while still using Evidently when
it is installed.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from modelpulse.app.core.interfaces.analyzer import ColumnSpec
from modelpulse.app.core.logging import get_logger

logger = get_logger(__name__)


def run_data_drift_report(
    reference: pd.DataFrame,
    current: pd.DataFrame,
    columns: ColumnSpec,
) -> dict[str, Any] | None:
    """Run an Evidently data-drift report and return its dict summary, or ``None``.

    Returns ``None`` when Evidently is not installed or the report cannot be produced, so
    monitors can fall back to their statistics-based computation.
    """
    try:
        from evidently import ColumnMapping
        from evidently.metric_preset import DataDriftPreset
        from evidently.report import Report
    except ImportError:
        logger.debug("evidently_not_installed")
        return None

    try:
        mapping = ColumnMapping(
            target=columns.target,
            prediction=columns.prediction,
            numerical_features=list(columns.numerical),
            categorical_features=list(columns.categorical),
        )
        report = Report(metrics=[DataDriftPreset()])
        report.run(reference_data=reference, current_data=current, column_mapping=mapping)
        summary = report.as_dict()
    except Exception as exc:
        logger.warning("evidently_report_failed", extra={"error": str(exc)})
        return None
    return summary if isinstance(summary, dict) else None


def dataset_drift_flag(summary: dict[str, Any] | None) -> float | None:
    """Extract the dataset-drift boolean from an Evidently summary as 1.0/0.0, or ``None``."""
    if not summary:
        return None
    try:
        for metric in summary.get("metrics", []):
            result = metric.get("result", {})
            if "dataset_drift" in result:
                return 1.0 if bool(result["dataset_drift"]) else 0.0
    except (AttributeError, TypeError):
        return None
    return None
