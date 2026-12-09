"""Focused tests for Phase 002 `decisions` contracts, comparisons, persistence, and service."""

from __future__ import annotations

import sqlite3
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from pfetl_analytics_studio.context import AppSessionManager
from pfetl_analytics_studio.data import DuckDBQueryPort, QueryCache
from pfetl_analytics_studio.decisions import (
    ComparatorKind,
    Confidence,
    Decision,
    DecisionScope,
    DecisionService,
    DecisionStatus,
    DriverBridgeStatus,
    MetricBasis,
    MetricUnit,
    Observation,
    PersistenceState,
    compare,
    latest_stock,
    ratio,
    reconcile_drivers,
    resolve_decision_scope,
    spending_persistence,
    sum_flows,
    to_decimal,
)
from pfetl_analytics_studio.semantic.periods import ComparisonMode, PeriodPreset, PeriodRequest
from tests.test_foundation_patch import _isolated_profile


def test_to_decimal_rejects_nan_infinity_and_bool() -> None:
    """Verify `to_decimal` rejects non-finite values and booleans."""
    assert to_decimal("123.45") == Decimal("123.45")
    assert to_decimal(0) == Decimal("0")
    assert to_decimal(float("nan")) is None
    assert to_decimal(float("inf")) is None
    assert to_decimal("-Infinity") is None
    assert to_decimal(True) is None
    assert to_decimal(None) is None


def test_sum_flows_latest_stock_ratio_and_compare_contracts() -> None:
    """Verify hand-calculated Phase 002 flows, stocks, ratios, and comparator edge cases."""
    sep_obs = sum_flows(
        [(date(2026, 9, 1), "50000")],
        [date(2026, 9, 1)],
        metric_id="spending.expense",
        currency_id="INR_INR",
    )
    oct_obs = sum_flows(
        [(date(2026, 10, 1), "60000")],
        [date(2026, 10, 1)],
        metric_id="spending.expense",
        currency_id="INR_INR",
    )
    comp = compare(oct_obs, sep_obs, comparator_kind=ComparatorKind.PRIOR_WINDOW)
    assert comp.confidence == Confidence.USABLE
    assert comp.absolute_delta == Decimal("10000")
    assert comp.relative_delta_pct == Decimal("20")

    # Duplicate month or missing month -> unavailable
    dup_obs = sum_flows(
        [(date(2026, 9, 1), "100"), (date(2026, 9, 1), "200")],
        [date(2026, 9, 1)],
        metric_id="spending.expense",
        currency_id="INR_INR",
    )
    assert dup_obs.confidence == Confidence.UNAVAILABLE
    assert "duplicate_month_rows" in dup_obs.reasons

    # Multi-month stock takes latest date, never sums
    stock_obs = latest_stock(
        [(date(2026, 9, 30), "980000"), (date(2026, 10, 31), "1000000")],
        date(2026, 9, 1),
        date(2026, 10, 31),
        metric_id="wealth.market_net_worth",
        currency_id="INR_INR",
    )
    assert stock_obs.value == Decimal("1000000")
    assert stock_obs.observation_date == date(2026, 10, 31)

    # Ratio over 2M flow components: 140,000 / 250,000 = 56%
    surplus = sum_flows(
        [(date(2026, 9, 1), 50000), (date(2026, 10, 1), 90000)],
        [date(2026, 9, 1), date(2026, 10, 1)],
        metric_id="spending.cash_surplus",
        currency_id="INR_INR",
    )
    income = sum_flows(
        [(date(2026, 9, 1), 100000), (date(2026, 10, 1), 150000)],
        [date(2026, 9, 1), date(2026, 10, 1)],
        metric_id="spending.cash_income",
        currency_id="INR_INR",
    )
    sr = ratio(surplus, income, metric_id="spending.savings_rate")
    assert sr.value == Decimal("56")

    # Zero, negative, and mixed-currency baselines
    def _money(v: str, ccy: str = "INR_INR") -> Observation:
        return Observation(
            metric_id="test.val",
            value=Decimal(v),
            unit=MetricUnit.MONEY,
            currency_id=ccy,
            basis=MetricBasis.FLOW,
        )

    c_zero = compare(_money("10"), _money("0"))
    assert c_zero.absolute_delta == Decimal("10")
    assert c_zero.relative_delta_pct is None

    c_neg = compare(_money("10"), _money("-5"))
    assert c_neg.absolute_delta == Decimal("15")
    assert c_neg.relative_delta_pct is None

    c_mix = compare(_money("12", "USD_USD"), _money("10", "INR_INR"))
    assert c_mix.confidence == Confidence.UNAVAILABLE
    assert c_mix.reason == "currency_mismatch"

    # Rate delta uses percentage_points and omits relative %
    r_curr = Observation(
        metric_id="rate", value=Decimal("50"), unit=MetricUnit.PERCENT, basis=MetricBasis.RATIO
    )
    r_base = Observation(
        metric_id="rate", value=Decimal("40"), unit=MetricUnit.PERCENT, basis=MetricBasis.RATIO
    )
    r_comp = compare(r_curr, r_base)
    assert r_comp.absolute_delta == Decimal("10")
    assert r_comp.delta_unit == MetricUnit.PERCENTAGE_POINTS
    assert r_comp.relative_delta_pct is None


def test_reconcile_drivers_and_spending_persistence() -> None:
    """Verify driver reconciliation, residual disclosure, near-zero share omission, and 6M persistence."""
    bridge = reconcile_drivers(
        [("cat_travel", "Travel", 14000), ("cat_other", "All Other", 46000)],
        [("cat_travel", "Travel", 5000), ("cat_other", "All Other", 45000)],
        Decimal("10000"),
    )
    assert bridge.status == DriverBridgeStatus.RECONCILED
    assert bridge.residual == Decimal("0")
    assert [d.entity_id for d in bridge.drivers] == ["cat_travel", "cat_other"]

    # Incomplete drivers -> residual disclosed
    bridge_inc = reconcile_drivers(
        [("cat_travel", "Travel", 14000)],
        [("cat_travel", "Travel", 5000)],
        Decimal("10000"),
    )
    assert bridge_inc.status == DriverBridgeStatus.RESIDUAL_DISCLOSED
    assert bridge_inc.residual == Decimal("1000")

    # Near-zero total omits share_of_change_pct
    bridge_zero = reconcile_drivers(
        [("a", "A", 100), ("b", "B", 100)],
        [("a", "A", 100), ("b", "B", 100)],
        Decimal("0"),
    )
    assert bridge_zero.status == DriverBridgeStatus.RECONCILED
    assert all(d.share_of_change_pct is None for d in bridge_zero.drivers)

    # 6-month persistence: persistent vs gap
    six_months = [
        (date(2026, 5, 1), 40000),
        (date(2026, 6, 1), 41000),
        (date(2026, 7, 1), 42000),
        (date(2026, 8, 1), 41000),
        (date(2026, 9, 1), 50000),
        (date(2026, 10, 1), 50000),
    ]
    res = spending_persistence(six_months, metric_kind="expense", currency_id="INR_INR")
    assert res.state == PersistenceState.PERSISTENT
    assert res.baseline_median == Decimal("41000")
    assert res.breach_mask == (False, True, True)

    # Gap in 6-month window -> insufficient_history
    gapped = six_months[:2] + six_months[3:]
    res_gap = spending_persistence(gapped, metric_kind="expense", currency_id="INR_INR")
    assert res_gap.state == PersistenceState.INSUFFICIENT_HISTORY


def test_decision_service_caching_invalid_family_and_stale_scope(tmp_path: Path) -> None:
    """Verify `DecisionService` dispatch, missing committed currency, cache, and stale rejection."""
    import duckdb

    prof = _isolated_profile(tmp_path)
    dcon = duckdb.connect(str(prof.duckdb_path))
    try:
        dcon.execute(
            'ALTER TABLE gold.cashflow_income_breakdown ADD COLUMN IF NOT EXISTS "CATEGORY_ID" VARCHAR;'
        )
        dcon.execute(
            'ALTER TABLE gold.cashflow_expense_breakdown ADD COLUMN IF NOT EXISTS "CATEGORY_ID" VARCHAR;'
        )
        dcon.execute(
            "ALTER TABLE gold.tax_financial_year_summary "
            'ADD COLUMN IF NOT EXISTS "Total_Ledger_Income" DOUBLE;'
        )
        dcon.execute(
            "ALTER TABLE gold.tax_financial_year_summary "
            'ADD COLUMN IF NOT EXISTS "Total_Investment_Gain_Loss" DOUBLE;'
        )
    finally:
        dcon.close()

    session = AppSessionManager(initial_profile=prof)
    ctx = session.ensure_hydrated()

    scope = resolve_decision_scope(
        ctx,
        PeriodRequest(preset=PeriodPreset.SELECTED_MONTH, selected_month="2026-10"),
        date(2026, 12, 1),
    )
    assert scope is not None
    assert scope.currency_id == "INR_INR"

    calls = 0

    def _sample_eval(s: DecisionScope, db: DuckDBQueryPort | None) -> Decision:
        nonlocal calls
        calls += 1
        assert db is not None
        return Decision(
            id="test.family",
            confidence=Confidence.USABLE,
            status=DecisionStatus.CONTEXT,
            args=(("currency", s.currency_id or "none"),),
        )

    svc = DecisionService({"test.family": _sample_eval})
    assert svc.evaluate(scope, ()) == ()
    with pytest.raises(ValueError, match="Unknown decision family"):
        svc.evaluate(scope, ("nonexistent.family",))

    cache = QueryCache()
    out1 = svc.evaluate(scope, ("test.family",), profile=prof, cache=cache)
    out2 = svc.evaluate(scope, ("test.family",), profile=prof, cache=cache)
    assert calls == 1
    assert out1 == out2

    # Stale scope (lock active) returns unavailable and does not call evaluator
    prof.lock_path.write_text("LOCK", encoding="utf-8")
    try:
        out_locked = svc.evaluate(scope, ("test.family",), profile=prof, cache=cache)
        assert out_locked[0].status == DecisionStatus.UNAVAILABLE
        assert calls == 1
    finally:
        prof.lock_path.unlink()

    # Missing committed DEFAULT_CURRENCY_ID -> None (never silent INR fallback)
    scon = sqlite3.connect(prof.control_plane_path)
    try:
        scon.execute("UPDATE cp_rules_snapshots SET canonical_payload = '{}';")
        scon.commit()
    finally:
        scon.close()
    ctx_no_ccy = session.refresh()
    scope_no_ccy = resolve_decision_scope(
        ctx_no_ccy,
        PeriodRequest(preset=PeriodPreset.SELECTED_MONTH, selected_month="2026-10"),
        date(2026, 12, 1),
    )
    assert scope_no_ccy is not None
    assert scope_no_ccy.currency_id is None
    assert (
        resolve_decision_scope(
            ctx_no_ccy,
            PeriodRequest(
                preset=PeriodPreset.SELECTED_MONTH,
                selected_month="2025-10",
                comparison_mode=ComparisonMode.SAME_PERIOD_PREVIOUS_YEAR,
            ),
            date(2026, 12, 1),
        )
        is not None
    )
