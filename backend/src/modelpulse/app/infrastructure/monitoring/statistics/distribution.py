"""Distribution-shift statistics.

Reusable, framework-agnostic implementations of the drift measures used across monitors:
Population Stability Index (PSI), Jensen-Shannon distance and Wasserstein distance. These
operate on one-dimensional numeric samples and are independent of any monitoring library.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from scipy.spatial.distance import jensenshannon
from scipy.stats import wasserstein_distance as _scipy_wasserstein

_EPSILON = 1e-10
_DEFAULT_PSI_BUCKETS = 10
_DEFAULT_HISTOGRAM_BINS = 20

FeatureValue = float | int | str | bool | None


def population_stability_index(
    reference: Sequence[float],
    current: Sequence[float],
    *,
    buckets: int = _DEFAULT_PSI_BUCKETS,
) -> float:
    """Return the PSI between a reference and current numeric sample."""
    ref = _to_numeric_array(reference)
    cur = _to_numeric_array(current)
    if ref.size == 0 or cur.size == 0:
        return 0.0
    edges = np.unique(np.quantile(ref, np.linspace(0.0, 1.0, buckets + 1)))
    if edges.size < 2:
        return 0.0
    ref_pct = _binned_distribution(ref, edges)
    cur_pct = _binned_distribution(cur, edges)
    return float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))


def jensen_shannon_distance(
    reference: Sequence[float],
    current: Sequence[float],
    *,
    bins: int = _DEFAULT_HISTOGRAM_BINS,
) -> float:
    """Return the Jensen-Shannon distance between two numeric samples (base 2, in [0, 1])."""
    ref = _to_numeric_array(reference)
    cur = _to_numeric_array(current)
    if ref.size == 0 or cur.size == 0:
        return 0.0
    low = float(min(ref.min(), cur.min()))
    high = float(max(ref.max(), cur.max()))
    if low == high:
        return 0.0
    edges = np.linspace(low, high, bins + 1)
    ref_hist = _normalize(np.histogram(ref, bins=edges)[0])
    cur_hist = _normalize(np.histogram(cur, bins=edges)[0])
    distance = jensenshannon(ref_hist, cur_hist, base=2)
    return 0.0 if np.isnan(distance) else float(distance)


def wasserstein_distance(reference: Sequence[float], current: Sequence[float]) -> float:
    """Return the first Wasserstein (earth-mover's) distance between two numeric samples."""
    ref = _to_numeric_array(reference)
    cur = _to_numeric_array(current)
    if ref.size == 0 or cur.size == 0:
        return 0.0
    return float(_scipy_wasserstein(ref, cur))


def categorical_psi(
    reference: Sequence[FeatureValue],
    current: Sequence[FeatureValue],
) -> float:
    """Return the PSI between two categorical samples using category frequencies."""
    categories = set(reference) | set(current)
    if not categories:
        return 0.0
    ref_counts = _category_counts(reference, categories)
    cur_counts = _category_counts(current, categories)
    ref_pct = _normalize(ref_counts)
    cur_pct = _normalize(cur_counts)
    return float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))


def _to_numeric_array(values: Sequence[float]) -> np.ndarray:
    """Coerce a sequence to a 1-D float array, dropping NaNs."""
    array = np.asarray(list(values), dtype=float)
    return array[~np.isnan(array)]


def _binned_distribution(values: np.ndarray, edges: np.ndarray) -> np.ndarray:
    """Return the normalized histogram of values over the given bin edges."""
    counts, _ = np.histogram(values, bins=edges)
    return _normalize(counts)


def _normalize(counts: np.ndarray) -> np.ndarray:
    """Convert raw counts to a smoothed probability distribution."""
    smoothed = counts.astype(float) + _EPSILON
    return smoothed / smoothed.sum()


def _category_counts(values: Sequence[FeatureValue], categories: set[FeatureValue]) -> np.ndarray:
    """Return counts per category in a stable category order."""
    ordered = sorted(categories, key=str)
    tally = dict.fromkeys(ordered, 0)
    for value in values:
        tally[value] += 1
    return np.asarray([tally[category] for category in ordered], dtype=float)
