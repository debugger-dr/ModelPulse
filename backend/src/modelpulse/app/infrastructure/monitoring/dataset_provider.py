"""Dataset provider.

Loads reference and current datasets from the artifact store and caches them by key so the
several monitors in a single run share one load instead of re-reading the same object.
"""

from __future__ import annotations

import io

import pandas as pd

from modelpulse.app.core.interfaces.artifact_store import ArtifactReader


class DatasetProvider:
    """Loads CSV datasets from the artifact store with per-instance caching."""

    def __init__(self, *, artifact_store: ArtifactReader) -> None:
        """Wire the provider with the artifact store and an empty cache."""
        self._artifact_store = artifact_store
        self._cache: dict[str, pd.DataFrame] = {}

    def load(self, key: str) -> pd.DataFrame:
        """Return the dataset for an artifact key, loading and caching it on first access."""
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        payload = self._artifact_store.get(key=key)
        frame = pd.read_csv(io.BytesIO(payload))
        self._cache[key] = frame
        return frame
