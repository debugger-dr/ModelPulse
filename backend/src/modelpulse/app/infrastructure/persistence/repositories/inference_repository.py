"""SQLAlchemy implementation of the inference-ingestion repository port."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Any, cast
from uuid import UUID

from sqlalchemy import CursorResult, bindparam, func, select, update

from modelpulse.app.domains.ingestion.contracts.inference import (
    GroundTruthRecord,
    InferenceRecord,
)
from modelpulse.app.infrastructure.persistence.mappers.inference_mapper import to_orm
from modelpulse.app.infrastructure.persistence.orm.inference_log import InferenceLogORM
from modelpulse.app.infrastructure.persistence.repositories.base import SqlAlchemyRepository


class SqlAlchemyInferenceRepository(SqlAlchemyRepository[InferenceLogORM]):
    """Persist and query collected inference observations in PostgreSQL."""

    model = InferenceLogORM

    async def add(self, record: InferenceRecord) -> None:
        """Persist a single inference record."""
        self._session.add(to_orm(record))
        await self._session.flush()

    async def add_batch(self, records: Sequence[InferenceRecord]) -> int:
        """Persist a batch of inference records and return the accepted count."""
        rows = [to_orm(record) for record in records]
        self._session.add_all(rows)
        await self._session.flush()
        return len(rows)

    async def attach_ground_truth(self, records: Sequence[GroundTruthRecord]) -> int:
        """Join ground-truth labels to existing inferences in a single batched statement."""
        if not records:
            return 0
        statement = (
            update(InferenceLogORM)
            .where(
                InferenceLogORM.model_id == bindparam("b_model_id"),
                InferenceLogORM.request_id == bindparam("b_request_id"),
            )
            .values(ground_truth=bindparam("b_ground_truth"))
        )
        params: list[dict[str, Any]] = [
            {
                "b_model_id": record.model_id,
                "b_request_id": record.request_id,
                "b_ground_truth": record.actual,
            }
            for record in records
        ]
        result = await self._session.execute(statement, params)
        matched = cast(CursorResult[Any], result).rowcount
        return matched if matched >= 0 else len(params)

    async def count_in_window(
        self,
        model_id: UUID,
        window_start: datetime,
        window_end: datetime,
    ) -> int:
        """Return the number of inferences recorded within a time window."""
        statement = (
            select(func.count())
            .select_from(InferenceLogORM)
            .where(
                InferenceLogORM.model_id == model_id,
                InferenceLogORM.predicted_at >= window_start,
                InferenceLogORM.predicted_at < window_end,
            )
        )
        total = await self._session.scalar(statement)
        return int(total or 0)
