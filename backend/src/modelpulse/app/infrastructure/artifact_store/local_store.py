"""Local-filesystem implementation of the artifact store port for development."""

from __future__ import annotations

from pathlib import Path
from uuid import UUID

from modelpulse.app.core.enums import ArtifactKind, ReportFormat
from modelpulse.app.core.interfaces.artifact_store import StoredArtifact


class LocalArtifactStore:
    """Store artifacts on the local filesystem under a root directory."""

    def __init__(self, *, root: Path) -> None:
        """Wire the store with the root directory artifacts are written under."""
        self._root = root

    def build_key(self, *, model_id: UUID, run_id: UUID | None, kind: ArtifactKind) -> str:
        """Compute the canonical relative path for an artifact."""
        raise NotImplementedError

    def put(
        self,
        *,
        key: str,
        data: bytes,
        kind: ArtifactKind,
        content_type: str,
    ) -> StoredArtifact:
        """Write an object to disk and return a reference to it."""
        raise NotImplementedError

    def get(self, *, key: str) -> bytes:
        """Read an object's raw bytes by key."""
        raise NotImplementedError

    def exists(self, *, key: str) -> bool:
        """Return whether a file exists for the given key."""
        raise NotImplementedError

    def presigned_url(self, *, key: str, fmt: ReportFormat) -> str:
        """Return a file URL for local download of an artifact."""
        raise NotImplementedError
