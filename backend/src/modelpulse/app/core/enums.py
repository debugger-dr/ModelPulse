"""Domain enumerations shared across all layers.

Centralising enums here removes magic strings from business logic and gives a single
source of truth for persisted, serialised and compared categorical values.
"""

from __future__ import annotations

from enum import StrEnum


class TaskType(StrEnum):
    """Supervised learning task of a monitored model."""

    CLASSIFICATION = "classification"
    REGRESSION = "regression"


class ModelStatus(StrEnum):
    """Lifecycle status of a registered model."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class DatasetType(StrEnum):
    """Role a dataset plays in a comparison."""

    REFERENCE = "reference"
    CURRENT = "current"


class ColumnType(StrEnum):
    """Semantic role of a column in the column mapping."""

    NUMERICAL = "numerical"
    CATEGORICAL = "categorical"
    DATETIME = "datetime"
    TARGET = "target"
    PREDICTION = "prediction"


class ReportType(StrEnum):
    """Category of analysis produced for a monitoring run."""

    DATA_DRIFT = "data_drift"
    PREDICTION_DRIFT = "prediction_drift"
    CONCEPT_DRIFT = "concept_drift"
    TARGET_DRIFT = "target_drift"
    DATA_QUALITY = "data_quality"
    PERFORMANCE = "performance"


class DriftDetectorType(StrEnum):
    """Detector strategy applied to an analysis report."""

    DATA_DRIFT = "data_drift"
    CONCEPT_DRIFT = "concept_drift"
    PREDICTION_DRIFT = "prediction_drift"


class MonitorType(StrEnum):
    """Category of monitor in the monitoring engine."""

    DATA_DRIFT = "data_drift"
    PREDICTION_DRIFT = "prediction_drift"
    CONCEPT_DRIFT = "concept_drift"
    FEATURE_DISTRIBUTION = "feature_distribution"
    FEATURE_IMPORTANCE = "feature_importance"


class MonitorStatus(StrEnum):
    """Execution outcome of a single monitor."""

    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


class Severity(StrEnum):
    """Severity assigned to a monitoring result based on drift magnitude."""

    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RunType(StrEnum):
    """How a monitoring run was initiated."""

    SCHEDULED = "scheduled"
    MANUAL = "manual"


class RunStatus(StrEnum):
    """Execution state of a monitoring run."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class RunTrigger(StrEnum):
    """System that triggered a monitoring run."""

    AIRFLOW = "airflow"
    API = "api"
    CLI = "cli"


class MetricName(StrEnum):
    """Canonical metric identifiers stored as a time series and exported to Prometheus."""

    DATASET_DRIFT_SHARE = "dataset_drift_share"
    DRIFTED_FEATURES_COUNT = "drifted_features_count"
    PREDICTION_DRIFT_SCORE = "prediction_drift_score"
    TARGET_DRIFT_SCORE = "target_drift_score"
    DATA_QUALITY_SCORE = "data_quality_score"
    MISSING_VALUES_SHARE = "missing_values_share"
    ACCURACY = "accuracy"
    PRECISION = "precision"
    RECALL = "recall"
    F1_SCORE = "f1_score"
    ROC_AUC = "roc_auc"
    RMSE = "rmse"
    MAE = "mae"
    R2 = "r2"


class ComparisonOperator(StrEnum):
    """Operator used to evaluate an alert rule threshold."""

    GT = "gt"
    GTE = "gte"
    LT = "lt"
    LTE = "lte"
    EQ = "eq"
    NEQ = "neq"


class AlertSeverity(StrEnum):
    """Severity assigned to an alert rule and the alerts it raises."""

    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class AlertStatus(StrEnum):
    """Lifecycle status of a raised alert."""

    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"


class AlertType(StrEnum):
    """Category of condition that raised an alert."""

    DRIFT_THRESHOLD_EXCEEDED = "drift_threshold_exceeded"
    ACCURACY_DEGRADATION = "accuracy_degradation"
    FEATURE_DRIFT_SEVERITY = "feature_drift_severity"


class NotificationChannelType(StrEnum):
    """Delivery mechanism for alert notifications."""

    WEBHOOK = "webhook"
    EMAIL = "email"
    SLACK = "slack"


class ReportFormat(StrEnum):
    """Serialisation format of a stored report artifact."""

    JSON = "json"
    HTML = "html"


class ArtifactKind(StrEnum):
    """Logical category of an object stored in the artifact store."""

    DATASET = "dataset"
    EVIDENTLY_HTML = "evidently_html"
    EVIDENTLY_JSON = "evidently_json"
    REPORT_SUMMARY = "report_summary"


class UserRole(StrEnum):
    """Role of an authenticated dashboard user (single organisation)."""

    ADMIN = "admin"
    VIEWER = "viewer"


class ApiKeyScope(StrEnum):
    """Capability granted to an API key."""

    INGEST = "ingest"
    READ = "read"
    ADMIN = "admin"


class ErrorCode(StrEnum):
    """Stable machine-readable error identifiers returned in error responses."""

    VALIDATION_ERROR = "validation_error"
    NOT_FOUND = "not_found"
    CONFLICT = "conflict"
    UNAUTHORIZED = "unauthorized"
    FORBIDDEN = "forbidden"
    MONITORING_FAILED = "monitoring_failed"
    DRIFT_ANALYSIS_FAILED = "drift_analysis_failed"
    INFERENCE_FAILED = "inference_failed"
    MODEL_NOT_DEPLOYED = "model_not_deployed"
    ARTIFACT_STORE_ERROR = "artifact_store_error"
    NOTIFICATION_FAILED = "notification_failed"
    INTERNAL_ERROR = "internal_error"
