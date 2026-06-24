"""Register-model use case."""

from __future__ import annotations

from modelpulse.app.core.enums import TaskType
from modelpulse.app.domains.models.contracts.model import Model
from modelpulse.app.domains.models.services.model_service import ModelService


class RegisterModelUseCase:
    """Register a new model under monitoring."""

    def __init__(self, *, model_service: ModelService) -> None:
        """Wire the use case with the model service."""
        self._model_service = model_service

    async def execute(
        self,
        *,
        name: str,
        version: str,
        task_type: TaskType,
        description: str | None,
    ) -> Model:
        """Register the model and return its stored representation."""
        raise NotImplementedError
