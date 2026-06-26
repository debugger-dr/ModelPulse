"""Composition root and shared FastAPI dependencies.

Dependencies constructed here are the only place where the API layer reaches into the
infrastructure layer to satisfy domain ports. Routers depend on these providers, never on
concrete adapters directly. Process-wide resources are resolved from ``app.state``.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from functools import lru_cache
from pathlib import Path
from typing import Annotated, cast

from fastapi import Depends, Request, Security
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from modelpulse.app.core.config import ArtifactStoreBackend, Settings, get_settings
from modelpulse.app.core.constants import API_KEY_HEADER
from modelpulse.app.core.exceptions import UnauthorizedError
from modelpulse.app.core.interfaces.artifact_store import ArtifactStore
from modelpulse.app.core.interfaces.inference_engine import InferenceEngine
from modelpulse.app.core.security.principals import ServicePrincipal, TokenProvider, UserPrincipal
from modelpulse.app.domains.alerts.rules.engine import RuleEngine
from modelpulse.app.domains.alerts.rules.factory import build_default_rules
from modelpulse.app.domains.alerts.services.alert_service import AlertService
from modelpulse.app.domains.alerts.services.notification_service import NotificationService
from modelpulse.app.domains.models.services.model_registry_service import ModelRegistryService
from modelpulse.app.domains.models.services.model_service import ModelService
from modelpulse.app.domains.monitoring.orchestrators.monitoring_orchestrator import (
    MonitoringOrchestrator,
)
from modelpulse.app.domains.serving.services.prediction_service import PredictionService
from modelpulse.app.infrastructure.artifact_store.local_store import LocalArtifactStore
from modelpulse.app.infrastructure.artifact_store.s3_store import S3ArtifactStore
from modelpulse.app.infrastructure.db.session import Database
from modelpulse.app.infrastructure.db.unit_of_work import SqlAlchemyUnitOfWork
from modelpulse.app.infrastructure.monitoring.dataset_provider import DatasetProvider
from modelpulse.app.infrastructure.monitoring.factory import build_default_monitors
from modelpulse.app.infrastructure.notifiers.factory import build_notifiers
from modelpulse.app.infrastructure.observability.prometheus import PrometheusMetrics
from modelpulse.app.infrastructure.persistence.repositories.alert_repository import (
    SqlAlchemyAlertRepository,
)
from modelpulse.app.infrastructure.persistence.repositories.inference_repository import (
    SqlAlchemyInferenceRepository,
)
from modelpulse.app.infrastructure.persistence.repositories.model_repository import (
    SqlAlchemyModelRepository,
)
from modelpulse.app.infrastructure.persistence.repositories.notification_channel_repository import (
    SqlAlchemyNotificationChannelRepository,
)
from modelpulse.app.infrastructure.security.api_key_service import ApiKeyService
from modelpulse.app.infrastructure.security.jwt_token_provider import JwtTokenProvider
from modelpulse.app.infrastructure.serving.joblib_inference_engine import JoblibInferenceEngine

_bearer_scheme = HTTPBearer(auto_error=False)
_api_key_scheme = APIKeyHeader(name=API_KEY_HEADER, auto_error=False)


def get_database(request: Request) -> Database:
    """Return the process-wide database resolved from application state."""
    return cast(Database, request.app.state.database)


async def get_session(
    database: Annotated[Database, Depends(get_database)],
) -> AsyncIterator[AsyncSession]:
    """Yield a request-scoped async database session."""
    async with database.session() as session:
        yield session


def get_unit_of_work(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> SqlAlchemyUnitOfWork:
    """Return a unit of work bound to the request-scoped session."""
    return SqlAlchemyUnitOfWork(session)


@lru_cache
def get_prometheus_metrics() -> PrometheusMetrics:
    """Return the process-wide Prometheus metric registry holder."""
    return PrometheusMetrics()


def get_token_provider() -> TokenProvider:
    """Return the JWT token provider."""
    return JwtTokenProvider(settings=get_settings().security)


def get_api_key_service() -> ApiKeyService:
    """Return the API-key verification service."""
    return ApiKeyService()


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
    provider: Annotated[TokenProvider, Depends(get_token_provider)],
) -> UserPrincipal:
    """Resolve the authenticated dashboard user from a bearer token."""
    if credentials is None:
        raise UnauthorizedError("Missing bearer token")
    provider.verify(credentials.credentials)
    raise NotImplementedError


async def get_service_principal(
    api_key: Annotated[str | None, Security(_api_key_scheme)],
    service: Annotated[ApiKeyService, Depends(get_api_key_service)],
) -> ServicePrincipal:
    """Resolve the authenticated machine client from an API key."""
    if api_key is None:
        raise UnauthorizedError("Missing API key")
    return service.verify(api_key)


SettingsDep = Annotated[Settings, Depends(get_settings)]
DatabaseDep = Annotated[Database, Depends(get_database)]
SessionDep = Annotated[AsyncSession, Depends(get_session)]
UnitOfWorkDep = Annotated[SqlAlchemyUnitOfWork, Depends(get_unit_of_work)]
CurrentUserDep = Annotated[UserPrincipal, Depends(get_current_user)]
ServicePrincipalDep = Annotated[ServicePrincipal, Depends(get_service_principal)]


def get_artifact_store(settings: SettingsDep) -> ArtifactStore:
    """Return the configured artifact store implementation."""
    store_settings = settings.artifact_store
    if store_settings.backend is ArtifactStoreBackend.S3:
        return S3ArtifactStore(settings=store_settings)
    return LocalArtifactStore(root=Path(store_settings.local_root))


def get_inference_engine(
    artifact_store: Annotated[ArtifactStore, Depends(get_artifact_store)],
) -> InferenceEngine:
    """Return the configured inference engine."""
    return JoblibInferenceEngine(artifact_store=artifact_store)


def get_model_repository(session: SessionDep) -> SqlAlchemyModelRepository:
    """Return the model repository bound to the request session."""
    return SqlAlchemyModelRepository(session)


def get_inference_repository(session: SessionDep) -> SqlAlchemyInferenceRepository:
    """Return the inference repository bound to the request session."""
    return SqlAlchemyInferenceRepository(session)


def get_model_registry_service(
    model_repository: Annotated[SqlAlchemyModelRepository, Depends(get_model_repository)],
) -> ModelRegistryService:
    """Return the model registry service."""
    return ModelRegistryService(model_repository=model_repository)


def get_prediction_service(
    registry: Annotated[ModelRegistryService, Depends(get_model_registry_service)],
    engine: Annotated[InferenceEngine, Depends(get_inference_engine)],
    inference_repository: Annotated[
        SqlAlchemyInferenceRepository, Depends(get_inference_repository)
    ],
) -> PredictionService:
    """Return the prediction service wired with its collaborators."""
    return PredictionService(
        registry=registry,
        engine=engine,
        inference_repository=inference_repository,
    )


def get_model_service(
    model_repository: Annotated[SqlAlchemyModelRepository, Depends(get_model_repository)],
) -> ModelService:
    """Return the model service."""
    return ModelService(model_repository=model_repository)


def get_dataset_provider(
    artifact_store: Annotated[ArtifactStore, Depends(get_artifact_store)],
) -> DatasetProvider:
    """Return a caching dataset provider over the artifact store."""
    return DatasetProvider(artifact_store=artifact_store)


def get_monitoring_orchestrator(
    dataset_provider: Annotated[DatasetProvider, Depends(get_dataset_provider)],
) -> MonitoringOrchestrator:
    """Return the monitoring orchestrator wired with the default monitor set."""
    return MonitoringOrchestrator(
        monitors=build_default_monitors(dataset_provider=dataset_provider)
    )


PredictionServiceDep = Annotated[PredictionService, Depends(get_prediction_service)]
ModelServiceDep = Annotated[ModelService, Depends(get_model_service)]
ModelRegistryServiceDep = Annotated[ModelRegistryService, Depends(get_model_registry_service)]
MonitoringOrchestratorDep = Annotated[MonitoringOrchestrator, Depends(get_monitoring_orchestrator)]


def get_alert_repository(session: SessionDep) -> SqlAlchemyAlertRepository:
    """Return the alert repository bound to the request session."""
    return SqlAlchemyAlertRepository(session)


def get_notification_channel_repository(
    session: SessionDep,
) -> SqlAlchemyNotificationChannelRepository:
    """Return the notification-channel repository bound to the request session."""
    return SqlAlchemyNotificationChannelRepository(session)


@lru_cache
def get_notification_service() -> NotificationService:
    """Return the process-wide notification service wired with all providers."""
    return NotificationService(notifiers=build_notifiers())


@lru_cache
def get_rule_engine() -> RuleEngine:
    """Return the process-wide rule engine wired with the default rule set."""
    return RuleEngine(rules=build_default_rules())


def get_alert_service(
    alert_repository: Annotated[SqlAlchemyAlertRepository, Depends(get_alert_repository)],
    channel_repository: Annotated[
        SqlAlchemyNotificationChannelRepository,
        Depends(get_notification_channel_repository),
    ],
    notification_service: Annotated[NotificationService, Depends(get_notification_service)],
) -> AlertService:
    """Return the alert service wired with its repositories and notifications."""
    return AlertService(
        alert_repository=alert_repository,
        channel_repository=channel_repository,
        notification_service=notification_service,
    )


AlertServiceDep = Annotated[AlertService, Depends(get_alert_service)]
RuleEngineDep = Annotated[RuleEngine, Depends(get_rule_engine)]
