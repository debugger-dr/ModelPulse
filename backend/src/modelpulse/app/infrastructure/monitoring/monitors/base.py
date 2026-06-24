"""Base monitor template.

Implements the cross-cutting concerns shared by every monitor exactly once: data loading,
timing, error and skip handling, and shaping the standardized result. Concrete monitors
implement only ``_evaluate`` plus their identity, keeping their bodies focused on the
measurement and free of duplicated boilerplate.
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Final

import pandas as pd

from modelpulse.app.core.enums import MonitorStatus, MonitorType, Severity
from modelpulse.app.core.logging import get_logger
from modelpulse.app.domains.monitoring.contracts.monitor_result import MonitoringResult
from modelpulse.app.domains.monitoring.contracts.monitoring_context import MonitoringContext
from modelpulse.app.infrastructure.monitoring.dataset_provider import DatasetProvider

logger = get_logger(__name__)

_MILLISECONDS: Final[float] = 1000.0

PSI_DRIFT_THRESHOLD: Final[float] = 0.2
_PSI_MEDIUM: Final[float] = 0.2
_PSI_HIGH: Final[float] = 0.3
_PSI_CRITICAL: Final[float] = 0.5

_SHARE_LOW: Final[float] = 0.25
_SHARE_MEDIUM: Final[float] = 0.5
_SHARE_HIGH: Final[float] = 0.75


class MonitorSkipped(Exception):  # noqa: N818 - a control-flow signal, not an error condition
    """Raised by a monitor when the data required to run it is absent."""


@dataclass(frozen=True, slots=True)
class MonitorEvaluation:
    """The measurement a concrete monitor produces, before result shaping."""

    metrics: Mapping[str, float]
    drift_detected: bool
    severity: Severity
    feature_metrics: Mapping[str, Mapping[str, float]] = field(default_factory=dict)


class BaseMonitor(ABC):
    """Template method base for monitors that compare a reference and current dataset."""

    def __init__(self, *, dataset_provider: DatasetProvider) -> None:
        """Wire the monitor with the dataset provider used to load its inputs."""
        self._dataset_provider = dataset_provider

    @property
    @abstractmethod
    def name(self) -> str:
        """Stable, unique monitor name."""

    @property
    @abstractmethod
    def monitor_type(self) -> MonitorType:
        """The category of monitoring this monitor performs."""

    @abstractmethod
    def _evaluate(
        self,
        context: MonitoringContext,
        reference: pd.DataFrame,
        current: pd.DataFrame,
    ) -> MonitorEvaluation:
        """Compute the monitor's metrics and drift verdict for the loaded datasets."""

    def run(self, context: MonitoringContext) -> MonitoringResult:
        """Load data, evaluate, and return a standardized result, never raising."""
        started = time.perf_counter()
        try:
            reference = self._dataset_provider.load(context.reference_key)
            current = self._dataset_provider.load(context.current_key)
            evaluation = self._evaluate(context, reference, current)
        except MonitorSkipped as skip:
            return self._result(started, MonitorStatus.SKIPPED, error=str(skip))
        except Exception as exc:
            logger.warning("monitor_failed", extra={"monitor": self.name, "error": str(exc)})
            return self._result(started, MonitorStatus.FAILED, error=str(exc))
        return MonitoringResult(
            monitor_name=self.name,
            monitor_type=self.monitor_type,
            execution_time_ms=self._elapsed_ms(started),
            status=MonitorStatus.SUCCESS,
            metrics=dict(evaluation.metrics),
            drift_detected=evaluation.drift_detected,
            severity=evaluation.severity,
            feature_metrics={key: dict(value) for key, value in evaluation.feature_metrics.items()},
        )

    def _result(
        self, started: float, status: MonitorStatus, *, error: str | None
    ) -> MonitoringResult:
        """Build a metric-less result for a skipped or failed execution."""
        return MonitoringResult(
            monitor_name=self.name,
            monitor_type=self.monitor_type,
            execution_time_ms=self._elapsed_ms(started),
            status=status,
            metrics={},
            drift_detected=False,
            severity=Severity.NONE,
            error=error,
        )

    @staticmethod
    def _elapsed_ms(started: float) -> float:
        """Return milliseconds elapsed since ``started``."""
        return (time.perf_counter() - started) * _MILLISECONDS


def severity_from_share(share: float) -> Severity:
    """Map a share of drifted features (0..1) to a severity."""
    if share <= 0.0:
        return Severity.NONE
    if share < _SHARE_LOW:
        return Severity.LOW
    if share < _SHARE_MEDIUM:
        return Severity.MEDIUM
    if share < _SHARE_HIGH:
        return Severity.HIGH
    return Severity.CRITICAL


def severity_from_psi(psi: float) -> Severity:
    """Map a PSI value to a severity using the conventional PSI bands."""
    if psi < _PSI_MEDIUM:
        return Severity.NONE if psi < PSI_DRIFT_THRESHOLD else Severity.MEDIUM
    if psi < _PSI_HIGH:
        return Severity.MEDIUM
    if psi < _PSI_CRITICAL:
        return Severity.HIGH
    return Severity.CRITICAL
