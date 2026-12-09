"""Immutable decision-layer value contracts and typed enums.

Owns
----
- Finite `Decimal` coercion (`to_decimal`).
- Frozen Pydantic models: `DecisionScope`, `Observation`, `Comparison`,
  `Driver`, `DriverBridge`, `EvidenceRef`, and `Decision`.

Does not own
------------
- Database I/O, NiceGUI rendering, or report formatting.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from pfetl_analytics_studio.context import WarehouseScope
from pfetl_analytics_studio.semantic.filters import FilterSet
from pfetl_analytics_studio.semantic.periods import PeriodContext

EvidenceKeyScalar = str | int | Decimal | date | bool | None


class MetricUnit(StrEnum):
    """Canonical physical unit for a decision observation."""

    MONEY = "money"
    PERCENT = "percent"
    PERCENTAGE_POINTS = "percentage_points"
    MONTHS = "months"
    COUNT = "count"
    DAYS = "days"


class MetricBasis(StrEnum):
    """Aggregation and time-window semantics for an observation."""

    FLOW = "flow"
    STOCK = "stock"
    RATIO = "ratio"
    NON_ADDITIVE = "non_additive"


class ObservationMeaning(StrEnum):
    """Epistemic origin of an observation value."""

    OBSERVED = "observed"
    DERIVED = "derived"
    ESTIMATE = "estimate"
    MODEL = "model"
    SCENARIO = "scenario"


class Confidence(StrEnum):
    """Trust/completeness level for an observation, comparison, or decision."""

    USABLE = "usable"
    LIMITED = "limited"
    UNAVAILABLE = "unavailable"


class ComparatorKind(StrEnum):
    """Explicit comparison baseline kind."""

    PRIOR_WINDOW = "prior_window"
    PRIOR_YEAR = "prior_year"
    PRIOR_FY = "prior_fy"
    CONFIGURED_TARGET = "configured_target"
    BENCHMARK = "benchmark"
    NONE = "none"


class DriverBridgeStatus(StrEnum):
    """Reconciliation status for a `DriverBridge`."""

    RECONCILED = "reconciled"
    RESIDUAL_DISCLOSED = "residual_disclosed"
    UNAVAILABLE = "unavailable"


class EvidenceKind(StrEnum):
    """Typed drill destination kind for `EvidenceRef`."""

    TRANSACTIONS = "transactions"
    ASSET = "asset"
    INVESTMENT = "investment"
    TAX = "tax"
    PLAN = "plan"
    DATASET = "dataset"
    OPERATION = "operation"


class DecisionStatus(StrEnum):
    """Quiet-attention status for a `Decision`."""

    CONTEXT = "context"
    MONITOR = "monitor"
    ATTENTION = "attention"
    UNAVAILABLE = "unavailable"


class PersistenceState(StrEnum):
    """Multi-month persistence classification."""

    NORMAL = "normal"
    EMERGING = "emerging"
    PERSISTENT = "persistent"
    RECOVERING = "recovering"
    INSUFFICIENT_HISTORY = "insufficient_history"


class DecisionAction(StrEnum):
    """Supported follow-up action IDs for a `Decision`."""

    INSPECT_EVIDENCE = "inspect_evidence"
    MONITOR = "monitor"
    REVIEW_TARGET = "review_target"
    COMPARE_SCENARIO = "compare_scenario"
    NO_IMMEDIATE_ACTION = "no_immediate_action"


def to_decimal(raw: Any) -> Decimal | None:
    """Convert `raw` to a finite, unrounded `Decimal`, or `None` if null/invalid."""
    if raw is None or isinstance(raw, bool):
        return None
    if isinstance(raw, Decimal):
        return raw if raw.is_finite() else None
    try:
        dec = Decimal(str(raw).strip()) if isinstance(raw, str) else Decimal(str(raw))
    except (InvalidOperation, ValueError):
        return None
    if not dec.is_finite():
        return None
    return dec


class DecisionScope(BaseModel):
    """Immutable analytical evaluation scope binding warehouse, periods, filters, and currency."""

    model_config = ConfigDict(frozen=True)

    warehouse: WarehouseScope
    current_period: PeriodContext
    baseline_period: PeriodContext | None = None
    comparator_kind: ComparatorKind = ComparatorKind.NONE
    filters: FilterSet = Field(default_factory=FilterSet)
    currency_id: str | None = None
    evaluation_date: date
    policy_version: str = "decision-v1"
    missing_recent_month: bool = False
    reasons: tuple[str, ...] = ()


class Observation(BaseModel):
    """Immutable scoped financial fact or derived measure."""

    model_config = ConfigDict(frozen=True)

    metric_id: str
    value: Decimal | None = None
    unit: MetricUnit
    currency_id: str | None = None
    basis: MetricBasis
    observation_date: date | None = None
    start: date | None = None
    end: date | None = None
    expected_count: int | None = None
    actual_count: int | None = None
    meaning: ObservationMeaning = ObservationMeaning.OBSERVED
    confidence: Confidence = Confidence.USABLE
    reasons: tuple[str, ...] = ()
    sources: tuple[tuple[str, str], ...] = ()

    @field_validator("sources")
    @classmethod
    def _sort_sources(cls, v: tuple[tuple[str, str], ...]) -> tuple[tuple[str, str], ...]:
        """Keep source `(table, column)` pairs deterministically ordered."""
        return tuple(sorted(set(v)))


class Comparison(BaseModel):
    """Deterministic comparison between a current `Observation` and a baseline `Observation`."""

    model_config = ConfigDict(frozen=True)

    current: Observation
    baseline: Observation | None = None
    comparator_kind: ComparatorKind = ComparatorKind.NONE
    absolute_delta: Decimal | None = None
    relative_delta_pct: Decimal | None = None
    delta_unit: MetricUnit | None = None
    confidence: Confidence = Confidence.UNAVAILABLE
    reason: str | None = None


class EvidenceRef(BaseModel):
    """Typed, scope-bound drill reference for an observation, driver, or decision."""

    model_config = ConfigDict(frozen=True)

    kind: EvidenceKind
    profile_id: str
    analytical_run_id: str | None = None
    generation: int = 0
    current_start: date | None = None
    current_end: date | None = None
    baseline_start: date | None = None
    baseline_end: date | None = None
    tab: str | None = None
    keys: tuple[tuple[str, EvidenceKeyScalar], ...] = ()
    filters: FilterSet = Field(default_factory=FilterSet)
    inspection_run_id: str | None = None

    @field_validator("keys")
    @classmethod
    def _sort_keys(
        cls, v: tuple[tuple[str, EvidenceKeyScalar], ...]
    ) -> tuple[tuple[str, EvidenceKeyScalar], ...]:
        """Sort literal evidence key pairs deterministically by key name."""
        return tuple(sorted(v, key=lambda item: item[0]))


class Driver(BaseModel):
    """Single entity contribution row within a `DriverBridge`."""

    model_config = ConfigDict(frozen=True)

    entity_id: str
    label: str
    current: Decimal | None = None
    baseline: Decimal | None = None
    delta: Decimal | None = None
    share_of_change_pct: Decimal | None = None
    evidence: EvidenceRef | None = None


class DriverBridge(BaseModel):
    """Signed category/entity attribution bridge reconciling drivers to a headline change."""

    model_config = ConfigDict(frozen=True)

    drivers: tuple[Driver, ...] = ()
    change: Decimal | None = None
    reconciled_total: Decimal | None = None
    residual: Decimal | None = None
    tolerance: Decimal | None = None
    status: DriverBridgeStatus = DriverBridgeStatus.UNAVAILABLE
    reason: str | None = None


class Decision(BaseModel):
    """Structured financial decision outcome emitted by `DecisionService`."""

    model_config = ConfigDict(frozen=True)

    id: str
    observations: tuple[Observation, ...] = ()
    comparisons: tuple[Comparison, ...] = ()
    bridge: DriverBridge | None = None
    confidence: Confidence = Confidence.UNAVAILABLE
    status: DecisionStatus = DecisionStatus.UNAVAILABLE
    persistence: PersistenceState = PersistenceState.INSUFFICIENT_HISTORY
    args: tuple[tuple[str, str], ...] = ()
    evidence: tuple[EvidenceRef, ...] = ()
    actions: tuple[DecisionAction, ...] = ()
    severity: int = 0

    @field_validator("severity")
    @classmethod
    def _validate_severity(cls, v: int) -> int:
        """Restrict severity to `0..3`."""
        if v < 0 or v > 3:
            raise ValueError(f"Decision severity must be in 0..3, got {v}.")
        return v

    @field_validator("args")
    @classmethod
    def _sort_args(cls, v: tuple[tuple[str, str], ...]) -> tuple[tuple[str, str], ...]:
        """Sort typed argument pairs deterministically by key."""
        return tuple(sorted(v, key=lambda item: item[0]))
