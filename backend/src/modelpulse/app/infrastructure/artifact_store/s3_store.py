"""S3/MinIO implementation of the artifact store port (boto3 in Phase 1)."""

from __future__ import annotations

from uuid import UUID

from modelpulse.app.core.config import ArtifactStoreSettings
from modelpulse.app.core.enums import ArtifactKind, ReportFormat
from modelpulse.app.core.interfaces.artifact_store import StoredArtifact


class S3ArtifactStore:
    """Store datasets and report artifacts in an S3-compatible bucket."""

    def __init__(self, *, settings: ArtifactStoreSettings) -> None:
        """Wire the store with its connection settings."""
        self._settings = settings

    def build_key(self, *, model_id: UUID, run_id: UUID | None, kind: ArtifactKind) -> str:
        """Compute the canonical object key for an artifact."""
        raise NotImplementedError

    def put(
        self,
        *,
        key: str,
        data: bytes,
        kind: ArtifactKind,
        content_type: str,
    ) -> StoredArtifact:
        """Upload an object to the bucket and return a reference to it."""
        raise NotImplementedError

    def get(self, *, key: str) -> bytes:
        """Download an object's raw bytes by key."""
        raise NotImplementedError

    def exists(self, *, key: str) -> bool:
        """Return whether an object exists for the given key."""
        raise NotImplementedError

    def presigned_url(self, *, key: str, fmt: ReportFormat) -> str:
        """Return a time-limited download URL for an artifact."""
        raise NotImplementedError
