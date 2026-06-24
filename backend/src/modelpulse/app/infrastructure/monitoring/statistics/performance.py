"""Model performance metrics.

Reusable classification and regression metric computations used by the concept-drift
monitor to compare model quality between the reference and current windows.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
)

_AVERAGE = "weighted"


def classification_metrics(
    y_true: Sequence[object],
    y_pred: Sequence[object],
) -> dict[str, float]:
    """Return accuracy, weighted precision, recall and F1 for classification predictions."""
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, average=_AVERAGE, zero_division=0.0)),
        "recall": float(recall_score(y_true, y_pred, average=_AVERAGE, zero_division=0.0)),
        "f1_score": float(f1_score(y_true, y_pred, average=_AVERAGE, zero_division=0.0)),
    }


def regression_metrics(
    y_true: Sequence[float],
    y_pred: Sequence[float],
) -> dict[str, float]:
    """Return RMSE, MAE and R^2 for regression predictions."""
    return {
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "r2": float(r2_score(y_true, y_pred)),
    }
