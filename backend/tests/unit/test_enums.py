from __future__ import annotations

import pytest

from modelpulse.app.core.enums import (
    AlertStatus,
    ComparisonOperator,
    MetricName,
    ReportType,
    TaskType,
)

ALL_ENUMS = [TaskType, ReportType, MetricName, ComparisonOperator, AlertStatus]


@pytest.mark.unit
@pytest.mark.parametrize("enum_cls", ALL_ENUMS)
def test_enum_values_are_unique(enum_cls: type) -> None:
    values = [member.value for member in enum_cls]
    assert len(values) == len(set(values))


@pytest.mark.unit
def test_enum_members_are_strings() -> None:
    assert TaskType.CLASSIFICATION == "classification"
    assert ReportType.DATA_DRIFT == "data_drift"
    assert ComparisonOperator.GTE == "gte"
