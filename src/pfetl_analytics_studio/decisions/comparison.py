"""Pure aggregation, comparison, and driver reconciliation primitives.

Owns
----
- `sum_flows`, `latest_stock`, `ratio`, `compare`, and `reconcile_drivers`.

Does not own
------------
- Database queries, NiceGUI presentation, or rounding for display.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from decimal import Decimal
from typing import Any

from pfetl_analytics_studio.decisions.models import (
    ComparatorKind,
    Comparison,
    Confidence,
    Driver,
    DriverBridge,
    DriverBridgeStatus,
    EvidenceRef,
    MetricBasis,
    MetricUnit,
    Observation,
    ObservationMeaning,
    to_decimal,
)

_ZERO = Decimal("0")
_ONE = Decimal("1")
_HUNDRED = Decimal("100")
_MIN_TOLERANCE = Decimal("0.01")
_REL_TOLERANCE = Decimal("1e-8")


def _combine_confidence(a: Confidence, b: Confidence) -> Confidence:
    """Return the lower confidence of two inputs."""
    if a == Confidence.UNAVAILABLE or b == Confidence.UNAVAILABLE:
        return Confidence.UNAVAILABLE
    if a == Confidence.LIMITED or b == Confidence.LIMITED:
        return Confidence.LIMITED
    return Confidence.USABLE


def sum_flows(
    rows: Sequence[tuple[date, Any]],
    months: Sequence[date],
    *,
    metric_id: str,
    unit: MetricUnit = MetricUnit.MONEY,
    currency_id: str | None = None,
    sources: tuple[tuple[str, str], ...] = (),
    meaning: ObservationMeaning = ObservationMeaning.OBSERVED,
    start: date | None = None,
    end: date | None = None,
) -> Observation:
    """Sum monthly flow rows only when every expected month is present once with a finite value."""
    expected_months = tuple(sorted(set(months)))
    expected_count = len(expected_months)
    win_start = start or (expected_months[0] if expected_months else None)
    win_end = end or (expected_months[-1] if expected_months else None)

    if expected_count == 0:
        return Observation(
            metric_id=metric_id,
            value=None,
            unit=unit,
            currency_id=currency_id,
            basis=MetricBasis.FLOW,
            start=win_start,
            end=win_end,
            expected_count=0,
            actual_count=0,
            meaning=meaning,
            confidence=Confidence.UNAVAILABLE,
            reasons=("empty_month_window",),
            sources=sources,
        )

    by_month: dict[date, Decimal] = {}
    duplicates: list[date] = []
    invalid_months: list[date] = []

    for m_date, raw_val in rows:
        if m_date not in expected_months:
            continue
        if m_date in by_month:
            duplicates.append(m_date)
            continue
        dec = to_decimal(raw_val)
        if dec is None:
            invalid_months.append(m_date)
            continue
        by_month[m_date] = dec

    reasons: list[str] = []
    if duplicates:
        reasons.append("duplicate_month_rows")
    if invalid_months:
        reasons.append("invalid_or_null_flow_value")
    missing = [m for m in expected_months if m not in by_month and m not in invalid_months]
    if missing:
        reasons.append("missing_month_rows")

    if reasons:
        return Observation(
            metric_id=metric_id,
            value=None,
            unit=unit,
            currency_id=currency_id,
            basis=MetricBasis.FLOW,
            start=win_start,
            end=win_end,
            expected_count=expected_count,
            actual_count=len(by_month),
            meaning=meaning,
            confidence=Confidence.UNAVAILABLE,
            reasons=tuple(reasons),
            sources=sources,
        )

    total = sum((by_month[m] for m in expected_months), _ZERO)
    return Observation(
        metric_id=metric_id,
        value=total,
        unit=unit,
        currency_id=currency_id,
        basis=MetricBasis.FLOW,
        observation_date=win_end,
        start=win_start,
        end=win_end,
        expected_count=expected_count,
        actual_count=len(by_month),
        meaning=meaning,
        confidence=Confidence.USABLE,
        reasons=(),
        sources=sources,
    )


def latest_stock(
    rows: Sequence[tuple[date, Any]],
    window_start: date | None,
    window_end: date | None,
    *,
    metric_id: str,
    unit: MetricUnit = MetricUnit.MONEY,
    currency_id: str | None = None,
    sources: tuple[tuple[str, str], ...] = (),
    meaning: ObservationMeaning = ObservationMeaning.OBSERVED,
) -> Observation:
    """Select the latest eligible stock observation within `[window_start, window_end]`."""
    if window_start is None or window_end is None or window_start > window_end:
        return Observation(
            metric_id=metric_id,
            value=None,
            unit=unit,
            currency_id=currency_id,
            basis=MetricBasis.STOCK,
            start=window_start,
            end=window_end,
            expected_count=1,
            actual_count=0,
            meaning=meaning,
            confidence=Confidence.UNAVAILABLE,
            reasons=("invalid_stock_window",),
            sources=sources,
        )

    in_window = [(d, val) for d, val in rows if window_start <= d <= window_end]
    if not in_window:
        return Observation(
            metric_id=metric_id,
            value=None,
            unit=unit,
            currency_id=currency_id,
            basis=MetricBasis.STOCK,
            start=window_start,
            end=window_end,
            expected_count=1,
            actual_count=0,
            meaning=meaning,
            confidence=Confidence.UNAVAILABLE,
            reasons=("missing_stock_observation",),
            sources=sources,
        )

    max_date = max(d for d, _ in in_window)
    at_max = [val for d, val in in_window if d == max_date]
    if len(at_max) > 1:
        return Observation(
            metric_id=metric_id,
            value=None,
            unit=unit,
            currency_id=currency_id,
            basis=MetricBasis.STOCK,
            observation_date=max_date,
            start=window_start,
            end=window_end,
            expected_count=1,
            actual_count=len(at_max),
            meaning=meaning,
            confidence=Confidence.UNAVAILABLE,
            reasons=("duplicate_stock_date",),
            sources=sources,
        )

    dec = to_decimal(at_max[0])
    if dec is None:
        return Observation(
            metric_id=metric_id,
            value=None,
            unit=unit,
            currency_id=currency_id,
            basis=MetricBasis.STOCK,
            observation_date=max_date,
            start=window_start,
            end=window_end,
            expected_count=1,
            actual_count=0,
            meaning=meaning,
            confidence=Confidence.UNAVAILABLE,
            reasons=("invalid_or_null_stock_value",),
            sources=sources,
        )

    return Observation(
        metric_id=metric_id,
        value=dec,
        unit=unit,
        currency_id=currency_id,
        basis=MetricBasis.STOCK,
        observation_date=max_date,
        start=window_start,
        end=window_end,
        expected_count=1,
        actual_count=1,
        meaning=meaning,
        confidence=Confidence.USABLE,
        reasons=(),
        sources=sources,
    )


def ratio(
    numerator: Observation,
    denominator: Observation,
    *,
    metric_id: str,
    unit: MetricUnit = MetricUnit.PERCENT,
    scale: Decimal = _HUNDRED,
    sources: tuple[tuple[str, str], ...] = (),
    meaning: ObservationMeaning = ObservationMeaning.DERIVED,
) -> Observation:
    """Compute `numerator / denominator * scale` once, requiring positive denominator."""
    merged_sources = tuple(sorted(set(sources) | set(numerator.sources) | set(denominator.sources)))
    conf = _combine_confidence(numerator.confidence, denominator.confidence)

    if conf == Confidence.UNAVAILABLE or numerator.value is None or denominator.value is None:
        return Observation(
            metric_id=metric_id,
            value=None,
            unit=unit,
            currency_id=None,
            basis=MetricBasis.RATIO,
            observation_date=numerator.observation_date or denominator.observation_date,
            start=numerator.start or denominator.start,
            end=numerator.end or denominator.end,
            meaning=meaning,
            confidence=Confidence.UNAVAILABLE,
            reasons=("incomplete_ratio_inputs",),
            sources=merged_sources,
        )

    if (
        numerator.unit == MetricUnit.MONEY
        and denominator.unit == MetricUnit.MONEY
        and (
            numerator.currency_id is None
            or denominator.currency_id is None
            or numerator.currency_id != denominator.currency_id
        )
    ):
        return Observation(
            metric_id=metric_id,
            value=None,
            unit=unit,
            currency_id=None,
            basis=MetricBasis.RATIO,
            observation_date=numerator.observation_date or denominator.observation_date,
            start=numerator.start or denominator.start,
            end=numerator.end or denominator.end,
            meaning=meaning,
            confidence=Confidence.UNAVAILABLE,
            reasons=("currency_mismatch",),
            sources=merged_sources,
        )

    if denominator.value <= _ZERO:
        return Observation(
            metric_id=metric_id,
            value=None,
            unit=unit,
            currency_id=None,
            basis=MetricBasis.RATIO,
            observation_date=numerator.observation_date or denominator.observation_date,
            start=numerator.start or denominator.start,
            end=numerator.end or denominator.end,
            meaning=meaning,
            confidence=Confidence.UNAVAILABLE,
            reasons=("non_positive_denominator",),
            sources=merged_sources,
        )

    val = (numerator.value / denominator.value) * scale
    return Observation(
        metric_id=metric_id,
        value=val,
        unit=unit,
        currency_id=None,
        basis=MetricBasis.RATIO,
        observation_date=numerator.observation_date or denominator.observation_date,
        start=numerator.start or denominator.start,
        end=numerator.end or denominator.end,
        expected_count=numerator.expected_count,
        actual_count=numerator.actual_count,
        meaning=meaning,
        confidence=conf,
        reasons=(),
        sources=merged_sources,
    )


def compare(
    current: Observation,
    baseline: Observation | None,
    *,
    comparator_kind: ComparatorKind = ComparatorKind.NONE,
) -> Comparison:
    """Compare two compatible observations with explicit unit, currency, and baseline guards."""
    if baseline is None:
        return Comparison(
            current=current,
            baseline=None,
            comparator_kind=comparator_kind,
            confidence=Confidence.UNAVAILABLE,
            reason="missing_baseline",
        )

    if (
        current.confidence == Confidence.UNAVAILABLE
        or baseline.confidence == Confidence.UNAVAILABLE
        or current.value is None
        or baseline.value is None
    ):
        return Comparison(
            current=current,
            baseline=baseline,
            comparator_kind=comparator_kind,
            confidence=Confidence.UNAVAILABLE,
            reason="unavailable_observation",
        )

    if current.metric_id != baseline.metric_id:
        return Comparison(
            current=current,
            baseline=baseline,
            comparator_kind=comparator_kind,
            confidence=Confidence.UNAVAILABLE,
            reason="metric_mismatch",
        )

    if current.unit != baseline.unit or current.basis != baseline.basis:
        return Comparison(
            current=current,
            baseline=baseline,
            comparator_kind=comparator_kind,
            confidence=Confidence.UNAVAILABLE,
            reason="unit_or_basis_mismatch",
        )

    if current.unit == MetricUnit.MONEY:
        if (
            current.currency_id is None
            or baseline.currency_id is None
            or current.currency_id != baseline.currency_id
        ):
            return Comparison(
                current=current,
                baseline=baseline,
                comparator_kind=comparator_kind,
                confidence=Confidence.UNAVAILABLE,
                reason="currency_mismatch",
            )
    elif current.currency_id != baseline.currency_id:
        return Comparison(
            current=current,
            baseline=baseline,
            comparator_kind=comparator_kind,
            confidence=Confidence.UNAVAILABLE,
            reason="currency_mismatch",
        )

    abs_delta = current.value - baseline.value
    conf = _combine_confidence(current.confidence, baseline.confidence)

    if current.unit == MetricUnit.PERCENT:
        return Comparison(
            current=current,
            baseline=baseline,
            comparator_kind=comparator_kind,
            absolute_delta=abs_delta,
            relative_delta_pct=None,
            delta_unit=MetricUnit.PERCENTAGE_POINTS,
            confidence=conf,
            reason=None,
        )

    if baseline.value > _ZERO:
        rel_pct = (abs_delta / baseline.value) * _HUNDRED
        reason = None
    else:
        rel_pct = None
        reason = "non_positive_baseline"

    return Comparison(
        current=current,
        baseline=baseline,
        comparator_kind=comparator_kind,
        absolute_delta=abs_delta,
        relative_delta_pct=rel_pct,
        delta_unit=current.unit,
        confidence=conf,
        reason=reason,
    )


def _index_driver_rows(
    rows: Sequence[tuple[str, str, Any]],
) -> tuple[dict[str, tuple[str, Decimal]] | None, str | None]:
    """Validate unique entity IDs and finite `Decimal` values for a driver side."""
    indexed: dict[str, tuple[str, Decimal]] = {}
    for entity_id, label, raw_amt in rows:
        if not entity_id:
            return None, "missing_entity_id"
        if entity_id in indexed:
            return None, f"duplicate_entity_id:{entity_id}"
        dec = to_decimal(raw_amt)
        if dec is None:
            return None, f"invalid_driver_value:{entity_id}"
        indexed[entity_id] = (label, dec)
    return indexed, None


def reconcile_drivers(
    current_rows: Sequence[tuple[str, str, Any]],
    baseline_rows: Sequence[tuple[str, str, Any]],
    headline_change: Any,
    *,
    current_covered: bool = True,
    baseline_covered: bool = True,
    entity_evidence: Mapping[str, EvidenceRef] | None = None,
) -> DriverBridge:
    """Full-outer-merge signed drivers and reconcile against `headline_change`."""
    if not current_covered or not baseline_covered:
        return DriverBridge(
            status=DriverBridgeStatus.UNAVAILABLE,
            reason="incomplete_driver_coverage",
        )

    headline = to_decimal(headline_change)
    if headline is None:
        return DriverBridge(
            status=DriverBridgeStatus.UNAVAILABLE,
            reason="invalid_headline_change",
        )

    curr_map, curr_err = _index_driver_rows(current_rows)
    if curr_err is not None or curr_map is None:
        return DriverBridge(status=DriverBridgeStatus.UNAVAILABLE, reason=curr_err)

    base_map, base_err = _index_driver_rows(baseline_rows)
    if base_err is not None or base_map is None:
        return DriverBridge(status=DriverBridgeStatus.UNAVAILABLE, reason=base_err)

    all_ids = sorted(set(curr_map.keys()) | set(base_map.keys()))
    raw_drivers: list[Driver] = []
    for eid in all_ids:
        c_label, c_val = curr_map.get(eid, ("", _ZERO))
        b_label, b_val = base_map.get(eid, ("", _ZERO))
        label = c_label or b_label or eid
        delta = c_val - b_val
        raw_drivers.append(
            Driver(
                entity_id=eid,
                label=label,
                current=c_val,
                baseline=b_val,
                delta=delta,
                share_of_change_pct=None,
                evidence=entity_evidence.get(eid) if entity_evidence else None,
            )
        )

    raw_drivers.sort(key=lambda d: (-(abs(d.delta) if d.delta is not None else _ZERO), d.entity_id))

    reconciled_total = sum((d.delta or _ZERO for d in raw_drivers), _ZERO)
    abs_driver_sum = sum((abs(d.delta or _ZERO) for d in raw_drivers), _ZERO)
    scale_base = max(_ONE, abs(headline), abs_driver_sum)
    tolerance = max(_MIN_TOLERANCE, _REL_TOLERANCE * scale_base)
    residual = headline - reconciled_total

    include_share = abs(headline) > tolerance
    final_drivers = tuple(
        d.model_copy(
            update={
                "share_of_change_pct": ((d.delta / headline) * _HUNDRED)
                if include_share and d.delta is not None
                else None
            }
        )
        for d in raw_drivers
    )

    status = (
        DriverBridgeStatus.RECONCILED
        if abs(residual) <= tolerance
        else DriverBridgeStatus.RESIDUAL_DISCLOSED
    )
    return DriverBridge(
        drivers=final_drivers,
        change=headline,
        reconciled_total=reconciled_total,
        residual=residual,
        tolerance=tolerance,
        status=status,
        reason=None if status == DriverBridgeStatus.RECONCILED else "residual_above_tolerance",
    )
