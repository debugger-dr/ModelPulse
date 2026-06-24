"""Scheduled drift-monitoring DAG.

Thin orchestration only: the DAG schedules windows and delegates all logic to the
framework-agnostic ``run_monitoring`` entrypoint in the backend package.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta

from airflow.decorators import dag, task

from modelpulse.app.core.enums import ReportType, RunTrigger, RunType
from modelpulse.app.tasks.run_monitoring import run_monitoring

DEFAULT_ARGS = {"retries": 2, "retry_delay": timedelta(minutes=5)}


@dag(
    schedule="@hourly",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    default_args=DEFAULT_ARGS,
    tags=["modelpulse", "drift"],
)
def drift_monitoring() -> None:
    """Run drift monitoring for each active model over the latest window."""

    @task
    def execute_window() -> None:
        """Execute monitoring for the scheduled window."""
        window_end = datetime.utcnow()
        window_start = window_end - timedelta(hours=1)
        asyncio.run(
            run_monitoring(
                model_id=_resolve_model_id(),
                window_start=window_start,
                window_end=window_end,
                report_types=(ReportType.DATA_DRIFT, ReportType.PREDICTION_DRIFT),
                run_type=RunType.SCHEDULED,
                trigger=RunTrigger.AIRFLOW,
            )
        )

    execute_window()


def _resolve_model_id() -> object:
    """Resolve the model to monitor for this DAG run (wired in Phase 4)."""
    raise NotImplementedError


drift_monitoring()
