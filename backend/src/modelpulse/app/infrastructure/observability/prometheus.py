"""Prometheus metric registry and exposition helpers.

Declares the gauges exported to Prometheus and renders them for the ``/metrics`` endpoint.
Metric values are populated by the monitoring pipeline; this module owns their definition
and exposition only.
"""

from __future__ import annotations

from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Gauge, generate_latest

from modelpulse.app.core.constants import PROMETHEUS_NAMESPACE

_MODEL_LABEL = "model"


class PrometheusMetrics:
    """Owns the metric registry and the gauges exported by the platform."""

    def __init__(self, registry: CollectorRegistry | None = None) -> None:
        """Create gauges against a dedicated (or provided) registry."""
        self.registry = registry or CollectorRegistry()
        self.dataset_drift_share = Gauge(
            "dataset_drift_share",
            "Share of features detected as drifted in the latest run.",
            labelnames=(_MODEL_LABEL,),
            namespace=PROMETHEUS_NAMESPACE,
            registry=self.registry,
        )
        self.drifted_features = Gauge(
            "drifted_features",
            "Number of features detected as drifted in the latest run.",
            labelnames=(_MODEL_LABEL,),
            namespace=PROMETHEUS_NAMESPACE,
            registry=self.registry,
        )
        self.active_alerts = Gauge(
            "active_alerts",
            "Number of active alerts per model.",
            labelnames=(_MODEL_LABEL,),
            namespace=PROMETHEUS_NAMESPACE,
            registry=self.registry,
        )

    def render(self) -> tuple[bytes, str]:
        """Render the current metric snapshot and its content type."""
        return generate_latest(self.registry), CONTENT_TYPE_LATEST
