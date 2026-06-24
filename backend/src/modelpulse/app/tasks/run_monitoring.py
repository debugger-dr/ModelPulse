"""Framework-agnostic monitoring entrypoint.

Invoked by Airflow DAGs and by an operational CLI. This module is a composition entrypoint
(like the API layer): it assembles the run-monitoring use case from infrastructure
adapters and executes it. Wiring is completed in Phase 4.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modelpulse.app.core.enums import ReportType, RunTrigger, RunType


async def run_monitoring(
    *,
    model_id: UUID,
    window_start: datetime,
    window_end: datetime,
    report_types: tuple[ReportType, ...],
    run_type: RunType = RunType.SCHEDULED,
    trigger: RunTrigger = RunTrigger.AIRFLOW,
) -> None:
    """Execute a monitoring run for a model over a window."""
    raise NotImplementedError
