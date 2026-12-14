"""Unit tests for ``semantic.metrics`` additivity and dimension guardrails."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from pfetl_analytics_studio.semantic.datasets import DatasetRegistry, DatasetSpec
from pfetl_analytics_studio.semantic.metrics import (
    DEFAULT_METRICS,
    MetricAggregation,
    MetricFormat,
    MetricOrigin,
    MetricRegistry,
    MetricSpec,
    make_metric,
)


def _registry() -> DatasetRegistry:
    """Return minimal single-dataset registry for metric contract tests."""
    return DatasetRegistry(
        [
            DatasetSpec(
                id="ds1",
                physical_table="gold.ds1",
                label="DS1",
                domain="Household",
                grain="Month",
                date_field="MONTH_END_DATE",
                allowed_dimensions=("MONTH_END_DATE", "CATEGORY_NAME"),
            )
        ]
    )


def test_metric_spec_rejects_non_additive_sum() -> None:
    """Non-additive metrics cannot specify ``MetricAggregation.SUM``."""
    with pytest.raises(ValidationError, match="Non-additive metric"):
        make_metric(
            "bad_ratio",
            "Bad Ratio",
            "ds1",
            '"Ratio"',
            MetricAggregation.SUM,
            MetricFormat.RATIO,
            "ratio",
            ("MONTH_END_DATE",),
            False,
            "Invalid.",
        )


def test_metric_registry_enforces_additivity_and_dimensions() -> None:
    """Ensure ``validate_query`` blocks unsafe aggregations and disallowed dimensions."""
    additive_m = make_metric(
        "flow_amt",
        "Flow Amount",
        "ds1",
        '"Amount"',
        MetricAggregation.SUM,
        MetricFormat.CURRENCY,
        "base_currency",
        ("MONTH_END_DATE",),
        True,
        "Additive flow.",
    )
    ratio_m = make_metric(
        "savings_rate",
        "Savings Rate",
        "ds1",
        '"Rate"',
        MetricAggregation.LATEST,
        MetricFormat.PERCENT,
        "percent",
        ("MONTH_END_DATE",),
        False,
        "Non-additive ratio.",
    )
    native_m = MetricSpec(
        id="native_val",
        label="Native",
        dataset="ds1",
        expression='"Val"',
        aggregation=MetricAggregation.NONE,
        format=MetricFormat.NUMBER,
        unit="number",
        allowed_dimensions=("MONTH_END_DATE",),
        additive=True,
        description="Native grain only.",
        origin=MetricOrigin.STUDIO_DERIVED,
    )
    reg = MetricRegistry(_registry(), (additive_m, ratio_m, native_m))

    assert reg.validate_query("flow_amt", ["MONTH_END_DATE"]).id == "flow_amt"
    with pytest.raises(ValueError, match="does not permit dimension"):
        reg.validate_query("flow_amt", ["CATEGORY_NAME"])
    with pytest.raises(ValueError, match="non-additive"):
        reg.validate_query("savings_rate", requested_aggregation=MetricAggregation.SUM)
    with pytest.raises(ValueError, match="requires native grain"):
        reg.validate_query("native_val", requested_aggregation=MetricAggregation.SUM)
    with pytest.raises(KeyError, match="Unknown metric ID"):
        reg.get("unknown")


def test_default_metrics_include_core_origin() -> None:
    """Confirm default metric registry populates canonical core metrics."""
    origins = {m.origin for m in DEFAULT_METRICS.list_metrics()}
    assert MetricOrigin.CORE in origins
    assert len(DEFAULT_METRICS.list_metrics()) == 256
