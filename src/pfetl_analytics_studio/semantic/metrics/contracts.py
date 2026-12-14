"""Semantic metric contracts, aggregation rules, and concise builder helper."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, model_validator


class MetricAggregation(StrEnum):
    """Approved aggregation semantics for a registered ``MetricSpec``."""

    SUM = "sum"
    AVG = "avg"
    LATEST = "latest"
    WEIGHTED = "weighted"
    NONE = "none"


class MetricFormat(StrEnum):
    """Display formatting classification for KPI cards, charts, and exports."""

    CURRENCY = "currency"
    PERCENT = "percent"
    RATIO = "ratio"
    NUMBER = "number"
    INTEGER = "integer"
    DATE = "date"


class MetricOrigin(StrEnum):
    """Distinguishes canonical PFETL Core measures from Studio-derived presentation metrics."""

    CORE = "core"
    STUDIO_DERIVED = "studio_derived"


class MetricSpec(BaseModel):
    """Semantic measure contract specifying safe aggregation and dimensional grain."""

    model_config = ConfigDict(frozen=True)

    id: str
    label: str
    dataset: str
    expression: str
    aggregation: MetricAggregation
    format: MetricFormat
    unit: str
    allowed_dimensions: tuple[str, ...]
    additive: bool
    description: str
    origin: MetricOrigin = MetricOrigin.CORE

    @model_validator(mode="after")
    def _validate_invariants(self) -> MetricSpec:
        """Reject empty identifiers or non-additive metrics configured with ``SUM``."""
        if not self.id.strip():
            raise ValueError("MetricSpec id cannot be empty.")
        if not self.expression.strip():
            raise ValueError(f"MetricSpec '{self.id}' expression cannot be empty.")
        if not self.additive and self.aggregation == MetricAggregation.SUM:
            raise ValueError(
                f"Non-additive metric '{self.id}' cannot use default aggregation 'sum'."
            )
        return self


MONTH_DIMS: tuple[str, ...] = ("MONTH_START_DATE", "MONTH_END_DATE")
MONTH_YM_DIMS: tuple[str, ...] = ("MONTH_START_DATE", "MONTH_END_DATE", "YEAR_MONTH")


def make_metric(
    metric_id: str,
    label: str,
    dataset: str,
    expression: str,
    aggregation: MetricAggregation,
    fmt: MetricFormat,
    unit: str,
    allowed_dimensions: tuple[str, ...],
    additive: bool,
    description: str,
    *,
    origin: MetricOrigin = MetricOrigin.CORE,
) -> MetricSpec:
    """Construct a ``MetricSpec`` concisely.

    Parameters
    ----------
    metric_id : str
        Unique semantic metric identifier.
    label : str
        Human-readable metric label.
    dataset : str
        Registered semantic dataset ID backing this measure.
    expression : str
        SQL column or aggregation-ready expression.
    aggregation : MetricAggregation
        Default safe aggregation method.
    fmt : MetricFormat
        Display formatting category.
    unit : str
        Unit identifier (e.g., ``base_currency``, ``ratio``, ``percent``).
    allowed_dimensions : tuple[str, ...]
        Permitted grouping dimensions for this metric.
    additive : bool
        Whether the measure is additive across rows/time.
    description : str
        Concise business definition of the metric.
    origin : MetricOrigin, optional
        Provenance classification (core vs Studio-derived).

    Returns
    -------
    MetricSpec
        Validated immutable metric specification.
    """
    return MetricSpec(
        id=metric_id,
        label=label,
        dataset=dataset,
        expression=expression,
        aggregation=aggregation,
        format=fmt,
        unit=unit,
        allowed_dimensions=allowed_dimensions,
        additive=additive,
        description=description,
        origin=origin,
    )


__all__ = [
    "MONTH_DIMS",
    "MONTH_YM_DIMS",
    "MetricAggregation",
    "MetricFormat",
    "MetricOrigin",
    "MetricSpec",
    "make_metric",
]
