"""Centralised exception hierarchy.

Every error raised intentionally by the platform derives from :class:`ModelPulseError`
and carries a stable :class:`~modelpulse.app.core.enums.ErrorCode`. The API layer maps
these to HTTP responses in a single place; no layer below ``api`` knows about HTTP.
"""

from __future__ import annotations

from typing import Any

from modelpulse.app.core.enums import ErrorCode


class ModelPulseError(Exception):
    """Base class for all domain and application errors."""

    code: ErrorCode = ErrorCode.INTERNAL_ERROR

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        """Initialise the error.

        Args:
            message: Human-readable description of the failure.
            details: Optional structured context safe to expose to clients.
        """
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ValidationError(ModelPulseError):
    """Raised when domain invariants or input constraints are violated."""

    code = ErrorCode.VALIDATION_ERROR


class NotFoundError(ModelPulseError):
    """Raised when a requested entity does not exist."""

    code = ErrorCode.NOT_FOUND


class ConflictError(ModelPulseError):
    """Raised when an operation conflicts with existing state."""

    code = ErrorCode.CONFLICT


class UnauthorizedError(ModelPulseError):
    """Raised when authentication is missing or invalid."""

    code = ErrorCode.UNAUTHORIZED


class ForbiddenError(ModelPulseError):
    """Raised when an authenticated principal lacks the required scope."""

    code = ErrorCode.FORBIDDEN


class MonitoringError(ModelPulseError):
    """Raised when a monitoring run cannot be completed."""

    code = ErrorCode.MONITORING_FAILED


class DriftAnalysisError(ModelPulseError):
    """Raised when the drift analyzer fails to produce a report."""

    code = ErrorCode.DRIFT_ANALYSIS_FAILED


class InferenceError(ModelPulseError):
    """Raised when the inference engine fails to produce a prediction."""

    code = ErrorCode.INFERENCE_FAILED


class ModelNotDeployedError(ModelPulseError):
    """Raised when a model cannot serve predictions because it is not deployed."""

    code = ErrorCode.MODEL_NOT_DEPLOYED


class ArtifactStoreError(ModelPulseError):
    """Raised when an artifact cannot be written to or read from object storage."""

    code = ErrorCode.ARTIFACT_STORE_ERROR


class NotificationError(ModelPulseError):
    """Raised when an alert notification cannot be delivered."""

    code = ErrorCode.NOTIFICATION_FAILED
