from __future__ import annotations

import pytest

from modelpulse.app.infrastructure.monitoring.statistics.distribution import (
    categorical_psi,
    jensen_shannon_distance,
    population_stability_index,
    wasserstein_distance,
)
from modelpulse.app.infrastructure.monitoring.statistics.performance import (
    classification_metrics,
    regression_metrics,
)

_NUMERIC = [float(i % 10) for i in range(200)]


@pytest.mark.unit
def test_psi_is_zero_for_identical_distributions() -> None:
    assert population_stability_index(_NUMERIC, _NUMERIC) < 1e-9


@pytest.mark.unit
def test_psi_is_positive_for_shifted_distribution() -> None:
    shifted = [value + 5.0 for value in _NUMERIC]
    assert population_stability_index(_NUMERIC, shifted) > 0.0


@pytest.mark.unit
def test_jensen_shannon_distance_is_within_unit_interval() -> None:
    reference = [0.0, 1.0, 2.0, 3.0, 4.0] * 40
    current = [4.0, 5.0, 6.0, 7.0, 8.0] * 40
    distance = jensen_shannon_distance(reference, current)
    assert 0.0 <= distance <= 1.0


@pytest.mark.unit
def test_wasserstein_is_zero_for_identical_samples() -> None:
    sample = [1.0, 2.0, 3.0, 4.0]
    assert wasserstein_distance(sample, sample) < 1e-9


@pytest.mark.unit
def test_categorical_psi_detects_frequency_shift() -> None:
    reference = ["a"] * 50 + ["b"] * 50
    current = ["a"] * 90 + ["b"] * 10
    assert categorical_psi(reference, current) > 0.0


@pytest.mark.unit
def test_classification_metrics_are_perfect_for_exact_predictions() -> None:
    metrics = classification_metrics([0, 1, 1, 0], [0, 1, 1, 0])
    assert metrics["accuracy"] == 1.0
    assert set(metrics) == {"accuracy", "precision", "recall", "f1_score"}


@pytest.mark.unit
def test_regression_metrics_are_zero_error_for_exact_predictions() -> None:
    metrics = regression_metrics([1.0, 2.0, 3.0], [1.0, 2.0, 3.0])
    assert metrics["rmse"] == 0.0
    assert metrics["mae"] == 0.0
