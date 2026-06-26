"""Object storage ports for datasets and report artifacts.

PostgreSQL holds metadata and summaries; large objects (datasets, Evidently HTML, full
JSON reports) live in MinIO/S3 behind these contracts. The read surface is split from the
write surface so read-only consumers (monitors, the inference engine) depend only on what
they use. Concrete adapters are provided by the infrastructure layer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from modelpulse.app.core.enums import ArtifactKind, ReportFormat


@dataclass(frozen=True, slots=True)
class StoredArtifact:
    """Reference to a persisted object in the artifact store."""

    uri: str
    key: str
    kind: ArtifactKind
    content_type: str
    size_bytes: int


class ArtifactReader(Protocol):
    """Read-only access to stored artifacts."""

    def get(self, *, key: str) -> bytes:
        """Read an object's raw bytes by key."""
        ...

    def exists(self, *, key: str) -> bool:
        """Return whether an object exists for the given key."""
        ...


class ArtifactStore(ArtifactReader, Protocol):
    """Full read/write access to binary artifacts addressed by a logical key."""

    def build_key(self, *, model_id: UUID, run_id: UUID | None, kind: ArtifactKind) -> str:
        """Compute the canonical object key for an artifact."""
        ...

    def put(
        self,
        *,
        key: str,
        data: bytes,
        kind: ArtifactKind,
        content_type: str,
    ) -> StoredArtifact:
        """Write an object and return a reference to it."""
        ...

    def presigned_url(self, *, key: str, fmt: ReportFormat) -> str:
        """Return a time-limited URL for direct client download of an artifact."""
        ...
