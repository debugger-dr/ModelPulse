"""The common monitor interface.

Every monitor implements this port: it advertises a stable name and type and exposes a
single ``run`` method that executes independently and returns a standardized
:class:`MonitoringResult`. Concrete, library-backed monitors live in the infrastructure
layer; the orchestrator depends only on this port.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from modelpulse.app.core.enums import MonitorType
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult
from modelpulse.app.domains.monitoring.contracts.monitoring_context import MonitoringContext


@runtime_checkable
class Monitor(Protocol):
    """A single, independently executable monitoring check."""

    @property
    def name(self) -> str:
        """Stable, unique monitor name."""
        ...

    @property
    def monitor_type(self) -> MonitorType:
        """The category of monitoring this monitor performs."""
        ...

    def run(self, context: MonitoringContext) -> MonitoringResult:
        """Execute the monitor over the context and return a standardized result."""
        ...
