from __future__ import annotations

from enum import StrEnum

import pytest

from modelpulse.app.core.enums import (
    AlertStatus,
    ComparisonOperator,
    MetricName,
    ReportType,
    TaskType,
)

ALL_ENUMS: list[type[StrEnum]] = [
    TaskType,
    ReportType,
    MetricName,
    ComparisonOperator,
    AlertStatus,
]


@pytest.mark.unit
@pytest.mark.parametrize("enum_cls", ALL_ENUMS)
def test_enum_values_are_unique(enum_cls: type[StrEnum]) -> None:
    values = [member.value for member in enum_cls]
    assert len(values) == len(set(values))


@pytest.mark.unit
def test_enum_members_are_strings() -> None:
    assert TaskType.CLASSIFICATION.value == "classification"
    assert ReportType.DATA_DRIFT.value == "data_drift"
    assert ComparisonOperator.GTE.value == "gte"
