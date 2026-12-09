"""Deterministic policy primitives for spending persistence and threshold evaluation.

Owns
----
- `PersistenceResult` and `spending_persistence` over the master 6-month window.

Does not own
------------
- Database queries or NiceGUI presentation.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.decisions.models import PersistenceState, to_decimal

_ZERO = Decimal("0")
_FIVE_PCT = Decimal("0.05")
_INR_FLOOR = Decimal("2500")
_PP_FLOOR = Decimal("3")
_INR_CURRENCY = "INR_INR"


class PersistenceResult(BaseModel):
    """Structured six-month persistence classification and breach mask."""

    model_config = ConfigDict(frozen=True)

    state: PersistenceState
    baseline_median: Decimal | None = None
    breach_mask: tuple[bool, ...] = ()
    used_months: tuple[date, ...] = ()
    reason: str | None = None


def _next_month_start(d: date) -> date:
    """Return the first day of the calendar month immediately following `d`."""
    if d.month == 12:
        return date(d.year + 1, 1, 1)
    return date(d.year, d.month + 1, 1)


def _median_of_three(values: Sequence[Decimal]) -> Decimal:
    """Return the exact median of three `Decimal` values."""
    ordered = sorted(values)
    return ordered[1]


def _extract_six_consecutive(
    rows: Sequence[tuple[date, Any]],
) -> tuple[tuple[date, ...], tuple[Decimal, ...]] | tuple[None, str]:
    """Validate and extract the latest 6 consecutive complete months with finite values."""
    if len(rows) < 6:
        return None, "fewer_than_six_months"

    seen: dict[date, Decimal] = {}
    for m_date, raw_val in rows:
        if m_date in seen:
            return None, "duplicate_month_in_window"
        dec = to_decimal(raw_val)
        if dec is None:
            return None, "invalid_value_in_window"
        seen[m_date] = dec

    ordered_months = sorted(seen.keys())[-6:]
    for idx in range(1, 6):
        if _next_month_start(ordered_months[idx - 1]) != ordered_months[idx]:
            return None, "non_consecutive_months"

    return tuple(ordered_months), tuple(seen[m] for m in ordered_months)


def spending_persistence(
    monthly_rows: Sequence[tuple[date, Any]],
    *,
    metric_kind: Literal["expense", "income", "savings_rate"],
    currency_id: str | None,
    surplus_rows: Sequence[tuple[date, Any]] | None = None,
) -> PersistenceResult:
    """Evaluate 6-month spending persistence (3-month median baseline vs 3 newest months)."""
    extracted = _extract_six_consecutive(monthly_rows)
    if extracted[0] is None:
        return PersistenceResult(
            state=PersistenceState.INSUFFICIENT_HISTORY,
            reason=str(extracted[1]),
        )
    months, values = extracted
    assert months is not None

    baseline_vals = values[:3]
    eval_vals = values[3:]
    baseline_median = _median_of_three(baseline_vals)
    is_inr = currency_id == _INR_CURRENCY

    surplus_median: Decimal | None = None
    surplus_eval: tuple[Decimal, ...] = ()
    if metric_kind == "savings_rate":
        if surplus_rows is None:
            return PersistenceResult(
                state=PersistenceState.INSUFFICIENT_HISTORY,
                used_months=months,
                reason="missing_surplus_series",
            )
        ext_surplus = _extract_six_consecutive(surplus_rows)
        if ext_surplus[0] is None or ext_surplus[0] != months:
            return PersistenceResult(
                state=PersistenceState.INSUFFICIENT_HISTORY,
                used_months=months,
                reason="surplus_window_mismatch",
            )
        surplus_vals = ext_surplus[1]
        assert isinstance(surplus_vals, tuple)
        surplus_median = _median_of_three(surplus_vals[:3])
        surplus_eval = surplus_vals[3:]

    mask: list[bool] = []
    for idx, val in enumerate(eval_vals):
        if metric_kind == "expense":
            if baseline_median <= _ZERO:
                if not is_inr:
                    return PersistenceResult(
                        state=PersistenceState.INSUFFICIENT_HISTORY,
                        baseline_median=baseline_median,
                        used_months=months,
                        reason="non_positive_non_inr_baseline",
                    )
                breach = (val - baseline_median) >= _INR_FLOOR
            else:
                pct_breach = (val - baseline_median) >= (baseline_median * _FIVE_PCT)
                amt_breach = (val - baseline_median) >= _INR_FLOOR if is_inr else True
                breach = pct_breach and amt_breach
        elif metric_kind == "income":
            if baseline_median <= _ZERO:
                return PersistenceResult(
                    state=PersistenceState.INSUFFICIENT_HISTORY,
                    baseline_median=baseline_median,
                    used_months=months,
                    reason="non_positive_income_baseline",
                )
            pct_breach = (baseline_median - val) >= (baseline_median * _FIVE_PCT)
            amt_breach = (baseline_median - val) >= _INR_FLOOR if is_inr else True
            breach = pct_breach and amt_breach
        else:
            assert surplus_median is not None
            pp_breach = (baseline_median - val) >= _PP_FLOOR
            if is_inr:
                surplus_breach = (surplus_median - surplus_eval[idx]) >= _INR_FLOOR
            else:
                if surplus_median <= _ZERO:
                    return PersistenceResult(
                        state=PersistenceState.INSUFFICIENT_HISTORY,
                        baseline_median=baseline_median,
                        used_months=months,
                        reason="non_positive_surplus_baseline",
                    )
                surplus_breach = surplus_eval[idx] < surplus_median
            breach = pp_breach and surplus_breach
        mask.append(breach)

    m0, m1, m2 = mask[0], mask[1], mask[2]
    if m2 and m1:
        state = PersistenceState.PERSISTENT
    elif m2 and not m1:
        state = PersistenceState.EMERGING
    elif (not m2) and m1 and m0:
        state = PersistenceState.RECOVERING
    else:
        state = PersistenceState.NORMAL

    return PersistenceResult(
        state=state,
        baseline_median=baseline_median,
        breach_mask=(m0, m1, m2),
        used_months=months,
        reason=None,
    )
