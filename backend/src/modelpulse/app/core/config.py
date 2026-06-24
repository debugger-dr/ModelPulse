"""Environment-driven application configuration.

All runtime configuration is sourced from environment variables (or a ``.env`` file)
using a nested ``MODELPULSE_<SECTION>__<FIELD>`` convention. Settings are immutable and
cached so the rest of the application depends on a single resolved instance.
"""

from __future__ import annotations

from enum import StrEnum
from functools import lru_cache

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from modelpulse.app.core.constants import (
    API_KEY_HEADER,
    DEFAULT_DATASET_DRIFT_SHARE_THRESHOLD,
    DEFAULT_DRIFT_STATTEST_THRESHOLD,
    JWT_ALGORITHM,
)

_DEFAULT_SECRET = "change-me"


class Environment(StrEnum):
    """Deployment environment the service is running in."""

    LOCAL = "local"
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class AppSettings(BaseSettings):
    """General application behaviour."""

    title: str = "ModelPulse"
    version: str = "0.1.0"
    environment: Environment = Environment.LOCAL
    debug: bool = False
    log_level: str = "INFO"
    json_logs: bool = True
    service_name: str = "modelpulse-api"

    @property
    def is_production(self) -> bool:
        """Return whether the service is running in the production environment."""
        return self.environment is Environment.PRODUCTION


class DatabaseSettings(BaseSettings):
    """PostgreSQL connection configuration."""

    host: str = "localhost"
    port: int = 5432
    user: str = "modelpulse"
    password: SecretStr = SecretStr("change-me")
    name: str = "modelpulse"
    pool_size: int = 10
    max_overflow: int = 20
    echo: bool = False

    @property
    def async_dsn(self) -> str:
        """Return the SQLAlchemy async (asyncpg) connection string."""
        password = self.password.get_secret_value()
        return f"postgresql+asyncpg://{self.user}:{password}@{self.host}:{self.port}/{self.name}"


class ArtifactStoreBackend(StrEnum):
    """Selects which artifact store implementation is used."""

    LOCAL = "local"
    S3 = "s3"


class ArtifactStoreSettings(BaseSettings):
    """MinIO/S3 object storage configuration for datasets and report artifacts."""

    backend: ArtifactStoreBackend = ArtifactStoreBackend.LOCAL
    local_root: str = ".artifacts"
    endpoint_url: str | None = None
    region: str = "us-east-1"
    access_key: SecretStr = SecretStr("")
    secret_key: SecretStr = SecretStr("")
    bucket: str = "modelpulse-artifacts"
    use_ssl: bool = True


class SecuritySettings(BaseSettings):
    """JWT and API-key authentication configuration."""

    jwt_secret: SecretStr = SecretStr(_DEFAULT_SECRET)
    jwt_algorithm: str = JWT_ALGORITHM
    access_token_expire_minutes: int = 60
    api_key_header: str = API_KEY_HEADER


class CorsSettings(BaseSettings):
    """Cross-origin resource sharing configuration for the dashboard."""

    allow_origins: list[str] = Field(default_factory=list)
    allow_credentials: bool = True
    allow_methods: list[str] = Field(default_factory=lambda: ["*"])
    allow_headers: list[str] = Field(default_factory=lambda: ["*"])


class MonitoringSettings(BaseSettings):
    """Default thresholds applied when a model defines none of its own."""

    stattest_threshold: float = DEFAULT_DRIFT_STATTEST_THRESHOLD
    dataset_drift_share_threshold: float = DEFAULT_DATASET_DRIFT_SHARE_THRESHOLD


class ObservabilitySettings(BaseSettings):
    """Metrics exposition configuration."""

    metrics_enabled: bool = True


class Settings(BaseSettings):
    """Root settings aggregating every configuration section."""

    model_config = SettingsConfigDict(
        env_prefix="MODELPULSE_",
        env_nested_delimiter="__",
        env_file=".env",
        extra="ignore",
    )

    app: AppSettings = Field(default_factory=AppSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    artifact_store: ArtifactStoreSettings = Field(default_factory=ArtifactStoreSettings)
    security: SecuritySettings = Field(default_factory=SecuritySettings)
    cors: CorsSettings = Field(default_factory=CorsSettings)
    monitoring: MonitoringSettings = Field(default_factory=MonitoringSettings)
    observability: ObservabilitySettings = Field(default_factory=ObservabilitySettings)

    @model_validator(mode="after")
    def _enforce_production_safety(self) -> Settings:
        """Reject insecure defaults when running in production."""
        if self.app.is_production:
            if self.app.debug:
                msg = "debug must be disabled in production"
                raise ValueError(msg)
            if self.security.jwt_secret.get_secret_value() == _DEFAULT_SECRET:
                msg = "security.jwt_secret must be set in production"
                raise ValueError(msg)
        return self


@lru_cache
def get_settings() -> Settings:
    """Return the cached, fully resolved application settings."""
    return Settings()
