"""Monitor registry factory.

Builds the default set of monitors injected into the orchestrator. Adding a monitor to the
engine is a one-line change here; no other module is modified (open for extension, closed
for modification).
"""

from __future__ import annotations

from modelpulse.app.domains.monitoring.monitors.base import Monitor
from modelpulse.app.infrastructure.monitoring.dataset_provider import DatasetProvider
from modelpulse.app.infrastructure.monitoring.monitors.concept_drift_monitor import (
    ConceptDriftMonitor,
)
from modelpulse.app.infrastructure.monitoring.monitors.data_drift_monitor import DataDriftMonitor
from modelpulse.app.infrastructure.monitoring.monitors.feature_distribution_monitor import (
    FeatureDistributionMonitor,
)
from modelpulse.app.infrastructure.monitoring.monitors.feature_importance_monitor import (
    FeatureImportanceMonitor,
)
from modelpulse.app.infrastructure.monitoring.monitors.prediction_drift_monitor import (
    PredictionDriftMonitor,
)


def build_default_monitors(*, dataset_provider: DatasetProvider) -> list[Monitor]:
    """Construct the default ordered set of monitors for the engine."""
    return [
        DataDriftMonitor(dataset_provider=dataset_provider),
        PredictionDriftMonitor(dataset_provider=dataset_provider),
        ConceptDriftMonitor(dataset_provider=dataset_provider),
        FeatureDistributionMonitor(dataset_provider=dataset_provider),
        FeatureImportanceMonitor(dataset_provider=dataset_provider),
    ]
