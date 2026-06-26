"""Local-filesystem implementation of the artifact store port for development."""

from __future__ import annotations

from pathlib import Path
from uuid import UUID

from modelpulse.app.core.enums import ArtifactKind, ReportFormat
from modelpulse.app.core.exceptions import ArtifactStoreError
from modelpulse.app.core.interfaces.artifact_store import StoredArtifact


class LocalArtifactStore:
    """Store artifacts on the local filesystem under a root directory."""

    def __init__(self, *, root: Path) -> None:
        """Wire the store with the root directory artifacts are written under."""
        self._root = root.resolve()

    def build_key(self, *, model_id: UUID, run_id: UUID | None, kind: ArtifactKind) -> str:
        """Compute the canonical relative path for an artifact."""
        if run_id is None:
            return f"models/{model_id}/{kind.value}"
        return f"models/{model_id}/runs/{run_id}/{kind.value}"

    def put(
        self,
        *,
        key: str,
        data: bytes,
        kind: ArtifactKind,
        content_type: str,
    ) -> StoredArtifact:
        """Write an object to disk and return a reference to it."""
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return StoredArtifact(
            uri=path.as_uri(),
            key=key,
            kind=kind,
            content_type=content_type,
            size_bytes=len(data),
        )

    def get(self, *, key: str) -> bytes:
        """Read an object's raw bytes by key."""
        path = self._path(key)
        if not path.is_file():
            raise ArtifactStoreError("artifact not found", details={"key": key})
        return path.read_bytes()

    def exists(self, *, key: str) -> bool:
        """Return whether a file exists for the given key."""
        return self._path(key).is_file()

    def presigned_url(self, *, key: str, fmt: ReportFormat) -> str:
        """Return a file URL for local download of an artifact."""
        return self._path(key).as_uri()

    def _path(self, key: str) -> Path:
        """Resolve an artifact key to an absolute path, rejecting traversal outside the root."""
        candidate = (self._root / key).resolve()
        if not candidate.is_relative_to(self._root):
            raise ArtifactStoreError("invalid artifact key", details={"key": key})
        return candidate
