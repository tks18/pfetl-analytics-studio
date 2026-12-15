"""Read-only Gold & Control Plane SQL queries for household budget variance."""

from __future__ import annotations

import json
import tomllib
from datetime import date
from typing import Any, cast

from pfetl_analytics_studio.analytics.household.models import (
    BudgetHealthFlags,
    BudgetMonthlyPoint,
)
from pfetl_analytics_studio.analytics.shared import (
    OverviewBreakupItem,
    OverviewKPI,
    as_date,
    as_float,
    table_exists,
    table_has_column,
)
from pfetl_analytics_studio.data import (
    ControlPlaneReader,
    ControlPlaneState,
    DuckDBQueryPort,
    RunProvenance,
)
from pfetl_analytics_studio.profile import PFETLProfile
from pfetl_analytics_studio.semantic import MetricFormat


def pick_col(
    duck_reader: DuckDBQueryPort,
    schema: str,
    table: str,
    candidates: tuple[str, ...],
    alias: str,
    *,
    table_alias: str = "",
    fallback: str = "NULL",
) -> str:
    """Return SQL select expression for the first existing column in `candidates`."""
    prefix = f"{table_alias}." if table_alias else ""
    for col in candidates:
        if table_has_column(duck_reader, schema, table, col):
            return f'{prefix}"{col}" AS {alias}'
    return f"{fallback} AS {alias}"


def as_bool(value: Any) -> bool | None:
    """Safely convert DuckDB boolean/int values to `bool | None`."""
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    text = str(value).strip().lower()
    if text in {"true", "1", "yes", "y"}:
        return True
    if text in {"false", "0", "no", "n"}:
        return False
    return None


def _normalize_pct(val: float | None) -> float | None:
    """Convert decimal rule ratios (0.4 -> 40.0) to percentage points."""
    if val is None:
        return None
    return val * 100.0 if abs(val) <= 1.0 else val


def query_budget_variance_series(
    duck_reader: DuckDBQueryPort,
    start_date: date,
    end_date: date,
) -> tuple[BudgetMonthlyPoint, ...]:
    """Query `gold.forecast_budget_variance` monthly series over `[start_date, end_date]`."""
    if not table_exists(duck_reader, "gold", "forecast_budget_variance"):
        return ()

    schema, table = "gold", "forecast_budget_variance"
    ym_expr = pick_col(
        duck_reader,
        schema,
        table,
        ("YEAR_MONTH",),
        "ym",
        fallback="strftime(\"MONTH_END_DATE\", '%Y-%m')",
    )

    rows = duck_reader.fetch_all(
        f"""
        SELECT
            "MONTH_END_DATE" AS m_end,
            {ym_expr},
            {pick_col(duck_reader, schema, table, ("Actual_Income", "Total_Income"), "act_inc")},
            {pick_col(duck_reader, schema, table, ("Budget_Income",), "bud_inc")},
            {pick_col(duck_reader, schema, table, ("Income_Variance",), "var_inc")},
            {pick_col(duck_reader, schema, table, ("Actual_Core_Expense", "Core_Expense"), "act_core")},
            {pick_col(duck_reader, schema, table, ("Budget_Core_Expense_Target", "Budget_Core_Expense"), "bud_core")},
            {pick_col(duck_reader, schema, table, ("Core_Variance", "Core_Expense_Variance"), "var_core")},
            {pick_col(duck_reader, schema, table, ("Actual_NonCore_Expense", "Actual_Non_Core_Expense", "NonCore_Expense"), "act_noncore")},
            {pick_col(duck_reader, schema, table, ("Budget_NonCore_Expense_Target", "Budget_Non_Core_Expense", "Budget_NonCore_Expense"), "bud_noncore")},
            {pick_col(duck_reader, schema, table, ("Non_Core_Variance", "NonCore_Expense_Variance"), "var_noncore")},
            {pick_col(duck_reader, schema, table, ("Actual_Investment", "Actual_Investments"), "act_inv")},
            {pick_col(duck_reader, schema, table, ("Budget_Investment_Target", "Budget_Investment", "Budget_Investments"), "bud_inv")},
            {pick_col(duck_reader, schema, table, ("Investment_Variance",), "var_inv")},
            {pick_col(duck_reader, schema, table, ("Investment_Deployed",), "inv_dep")},
            {pick_col(duck_reader, schema, table, ("Investment_Redeemed",), "inv_red")},
            {pick_col(duck_reader, schema, table, ("Budget_Surplus_Buffer",), "bud_buf")},
            {pick_col(duck_reader, schema, table, ("Actual_Savings",), "act_sav")},
            {pick_col(duck_reader, schema, table, ("Rule_Core_Pct_Budget", "Rule_Core_Pct"), "r_core")},
            {pick_col(duck_reader, schema, table, ("Rule_NonCore_Pct_Budget", "Rule_Non_Core_Pct", "Rule_NonCore_Pct"), "r_noncore")},
            {pick_col(duck_reader, schema, table, ("Rule_Investment_Pct_Budget", "Rule_Investment_Pct"), "r_inv")},
            {pick_col(duck_reader, schema, table, ("Emergency_Fund_Target",), "em_target")},
            {pick_col(duck_reader, schema, table, ("Emergency_Fund_Actual", "Liquid_Cash_Balance"), "em_actual")},
            {pick_col(duck_reader, schema, table, ("Emergency_Fund_Gap",), "em_gap")},
            {pick_col(duck_reader, schema, table, ("Zero_Income_Runway_Months", "Emergency_Fund_Runway_Months", "Runway_Months"), "runway")},
            {pick_col(duck_reader, schema, table, ("Emergency_Target_Months",), "target_runway")},
            {pick_col(duck_reader, schema, table, ("Is_Core_Overspent", "Is_Overspent"), "f_core_over")},
            {pick_col(duck_reader, schema, table, ("Is_NonCore_Overspent", "Is_Non_Core_Overspent"), "f_nc_over")},
            {pick_col(duck_reader, schema, table, ("Is_Investment_Underfunded", "Is_Underfunded"), "f_inv_under")},
            {pick_col(duck_reader, schema, table, ("Is_Income_Volatile",), "f_inc_vol")},
            {pick_col(duck_reader, schema, table, ("Is_Budget_Month_Healthy", "Is_Budget_Healthy", "Is_Healthy"), "f_healthy")}
        FROM gold.forecast_budget_variance
        WHERE "MONTH_END_DATE" >= ? AND "MONTH_START_DATE" <= ?
        ORDER BY "MONTH_END_DATE" ASC;
        """,
        (start_date, end_date),
    )

    points: list[BudgetMonthlyPoint] = []
    for row in rows:
        dt = as_date(row.get("m_end"))
        if dt is None:
            continue
        act_inc = as_float(row.get("act_inc"))
        bud_inc = as_float(row.get("bud_inc"))
        act_core = as_float(row.get("act_core"))
        bud_core = as_float(row.get("bud_core"))
        act_nc = as_float(row.get("act_noncore"))
        bud_nc = as_float(row.get("bud_noncore"))
        act_inv = as_float(row.get("act_inv"))
        bud_inv = as_float(row.get("bud_inv"))

        r_core = _normalize_pct(as_float(row.get("r_core")))
        r_nc = _normalize_pct(as_float(row.get("r_noncore")))
        r_inv = _normalize_pct(as_float(row.get("r_inv")))
        r_buf = (
            max(0.0, 100.0 - (r_core + r_nc + r_inv))
            if r_core is not None and r_nc is not None and r_inv is not None
            else None
        )
        points.append(
            BudgetMonthlyPoint(
                month_end=dt,
                year_month=str(row.get("ym") or dt.strftime("%Y-%m")),
                actual_income=act_inc,
                budget_income=bud_inc,
                income_variance=(
                    as_float(row.get("var_inc"))
                    if row.get("var_inc") is not None
                    else (
                        act_inc - bud_inc if act_inc is not None and bud_inc is not None else None
                    )
                ),
                actual_core=act_core,
                budget_core=bud_core,
                core_variance=(
                    as_float(row.get("var_core"))
                    if row.get("var_core") is not None
                    else (
                        act_core - bud_core
                        if act_core is not None and bud_core is not None
                        else None
                    )
                ),
                actual_non_core=act_nc,
                budget_non_core=bud_nc,
                non_core_variance=(
                    as_float(row.get("var_noncore"))
                    if row.get("var_noncore") is not None
                    else (act_nc - bud_nc if act_nc is not None and bud_nc is not None else None)
                ),
                actual_investment=act_inv,
                budget_investment=bud_inv,
                investment_variance=(
                    as_float(row.get("var_inv"))
                    if row.get("var_inv") is not None
                    else (
                        act_inv - bud_inv if act_inv is not None and bud_inv is not None else None
                    )
                ),
                investment_deployed=as_float(row.get("inv_dep")),
                investment_redeemed=as_float(row.get("inv_red")),
                budget_surplus_buffer=as_float(row.get("bud_buf")),
                actual_savings=as_float(row.get("act_sav")),
                rule_core_pct=r_core,
                rule_non_core_pct=r_nc,
                rule_investment_pct=r_inv,
                rule_buffer_pct=r_buf,
                emergency_target=as_float(row.get("em_target")),
                emergency_actual=as_float(row.get("em_actual")),
                emergency_gap=as_float(row.get("em_gap")),
                runway_months=as_float(row.get("runway")),
                target_runway_months=as_float(row.get("target_runway")),
                flags=BudgetHealthFlags(
                    is_core_overspent=as_bool(row.get("f_core_over")),
                    is_non_core_overspent=as_bool(row.get("f_nc_over")),
                    is_investment_underfunded=as_bool(row.get("f_inv_under")),
                    is_income_volatile=as_bool(row.get("f_inc_vol")),
                    is_budget_healthy=as_bool(row.get("f_healthy")),
                ),
            )
        )
    return tuple(points)


def load_rules_budget_overlay(
    profile: PFETLProfile,
    provenance: RunProvenance | None,
) -> str | None:
    """Format optional FinancialRules budget allocation overlay string for tooltips."""
    raw_rules: dict[str, Any] = {}
    if provenance is not None and provenance.rules_snapshot_id:
        try:
            cp = ControlPlaneReader(profile)
            if cp.get_state() == ControlPlaneState.AVAILABLE and cp.table_exists(
                "cp_rules_snapshots"
            ):
                row = cp.fetch_one(
                    "SELECT content_json FROM cp_rules_snapshots WHERE snapshot_id = ? LIMIT 1;",
                    (provenance.rules_snapshot_id,),
                )
                if row and row.get("content_json"):
                    parsed = json.loads(str(row["content_json"]))
                    if isinstance(parsed, dict):
                        raw_rules = cast(dict[str, Any], parsed)
        except Exception:  # noqa: BLE001
            raw_rules = {}
    if not raw_rules and profile.rules_path.exists():
        try:
            raw_rules = tomllib.loads(profile.rules_path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            raw_rules = {}
    budget_cfg_raw = raw_rules.get("budget")
    if not isinstance(budget_cfg_raw, dict):
        return None
    budget_cfg = cast(dict[str, Any], budget_cfg_raw)
    alloc_raw = budget_cfg.get("income_allocation")
    if not isinstance(alloc_raw, dict):
        return None
    alloc = cast(dict[str, Any], alloc_raw)
    core_pct = _normalize_pct(as_float(alloc.get("core_pct") or alloc.get("core_expense_pct")))
    nc_pct = _normalize_pct(
        as_float(alloc.get("non_core_pct") or alloc.get("non_core_expense_pct"))
    )
    inv_pct = _normalize_pct(as_float(alloc.get("investment_pct")))
    buf_pct = (
        max(0.0, 100.0 - (core_pct + nc_pct + inv_pct))
        if core_pct is not None and nc_pct is not None and inv_pct is not None
        else None
    )
    parts = [
        f"Core {core_pct:.0f}%" if core_pct is not None else "",
        f"Non-Core {nc_pct:.0f}%" if nc_pct is not None else "",
        f"Invest {inv_pct:.0f}%" if inv_pct is not None else "",
        f"Buffer {buf_pct:.0f}%" if buf_pct is not None else "",
    ]
    summary = " / ".join(p for p in parts if p)
    return f"Rule Split: {summary}" if summary else None


def build_budget_kpis(
    rows: tuple[BudgetMonthlyPoint, ...],
    rules_overlay: str | None,
    *,
    comp_rows: tuple[BudgetMonthlyPoint, ...] = (),
    comp_label: str = "Prior",
) -> tuple[OverviewKPI, ...]:
    """Build Budget Variance KPI cards from Gold `forecast_budget_variance` rows."""
    latest = rows[-1]
    as_of = latest.month_end
    act_inc = sum(r.actual_income or 0.0 for r in rows)
    bud_inc = sum(r.budget_income or 0.0 for r in rows)
    inc_var = act_inc - bud_inc if any(r.budget_income is not None for r in rows) else None
    inc_var_pct = (inc_var / bud_inc) if inc_var is not None and bud_inc else None

    act_core = sum(r.actual_core or 0.0 for r in rows)
    bud_core = sum(r.budget_core or 0.0 for r in rows)
    core_var = act_core - bud_core if any(r.budget_core is not None for r in rows) else None

    act_nc = sum(r.actual_non_core or 0.0 for r in rows)
    bud_nc = sum(r.budget_non_core or 0.0 for r in rows)
    nc_var = act_nc - bud_nc if any(r.budget_non_core is not None for r in rows) else None

    act_inv = sum(r.actual_investment or 0.0 for r in rows)
    bud_inv = sum(r.budget_investment or 0.0 for r in rows)
    inv_var = act_inv - bud_inv if any(r.budget_investment is not None for r in rows) else None

    def _pct_delta(cur: float, prev: float | None) -> float | None:
        if prev is None or prev == 0:
            return None
        return (cur - prev) / abs(prev)

    comp_core = sum(r.actual_core or 0.0 for r in comp_rows) if comp_rows else None
    comp_nc = sum(r.actual_non_core or 0.0 for r in comp_rows) if comp_rows else None
    comp_inv = sum(r.actual_investment or 0.0 for r in comp_rows) if comp_rows else None
    _ = comp_core, comp_nc, comp_inv, _pct_delta, comp_label

    overlay_tip = f" {rules_overlay}" if rules_overlay else ""

    inc_card = OverviewKPI(
        kpi_id="budget_actual_income",
        label="Actual vs Budget Income",
        value=act_inc if any(r.actual_income is not None for r in rows) else None,
        format=MetricFormat.CURRENCY,
        delta_value=inc_var_pct,
        delta_format=MetricFormat.PERCENT,
        delta_label="vs Target",
        subtitle="Volatile Income" if latest.flags.is_income_volatile else "Stable vs Target",
        source_table="gold.forecast_budget_variance",
        as_of_date=as_of,
        drill_route="/household",
        available=any(r.actual_income is not None for r in rows),
        tooltip=f"Canonical Actual_Income vs Budget_Income.{overlay_tip}",
        breakups=(
            OverviewBreakupItem(label="Target", value=bud_inc if bud_inc else None),
            OverviewBreakupItem(label="Variance", value=inc_var),
        ),
    )
    core_card = OverviewKPI(
        kpi_id="budget_core_spend",
        label="Core Expense vs Target",
        value=act_core if any(r.actual_core is not None for r in rows) else None,
        format=MetricFormat.CURRENCY,
        subtitle=(
            "Core Overspent"
            if latest.flags.is_core_overspent
            else f"Rule: {latest.rule_core_pct:.1f}%"
            if latest.rule_core_pct is not None
            else "Within Core Target"
        ),
        source_table="gold.forecast_budget_variance",
        as_of_date=as_of,
        drill_route="/household",
        available=any(r.actual_core is not None for r in rows),
        tooltip=f"Canonical Actual_Core_Expense vs Budget_Core_Expense.{overlay_tip}",
        breakups=(
            OverviewBreakupItem(label="Target", value=bud_core if bud_core else None),
            OverviewBreakupItem(label="Variance", value=core_var),
            OverviewBreakupItem(
                label="Rule %",
                value=latest.rule_core_pct / 100.0 if latest.rule_core_pct is not None else None,
                format=MetricFormat.PERCENT,
            ),
        ),
    )
    nc_card = OverviewKPI(
        kpi_id="budget_non_core_spend",
        label="Non-Core vs Target",
        value=act_nc if any(r.actual_non_core is not None for r in rows) else None,
        format=MetricFormat.CURRENCY,
        subtitle=(
            "Non-Core Overspent"
            if latest.flags.is_non_core_overspent
            else f"Rule: {latest.rule_non_core_pct:.1f}%"
            if latest.rule_non_core_pct is not None
            else "Within Lifestyle Target"
        ),
        source_table="gold.forecast_budget_variance",
        as_of_date=as_of,
        drill_route="/household",
        available=any(r.actual_non_core is not None for r in rows),
        tooltip=f"Canonical Actual_Non_Core_Expense vs Budget_Non_Core_Expense.{overlay_tip}",
        breakups=(
            OverviewBreakupItem(label="Target", value=bud_nc if bud_nc else None),
            OverviewBreakupItem(label="Variance", value=nc_var),
            OverviewBreakupItem(
                label="Rule %",
                value=(
                    latest.rule_non_core_pct / 100.0
                    if latest.rule_non_core_pct is not None
                    else None
                ),
                format=MetricFormat.PERCENT,
            ),
        ),
    )
    inv_card = OverviewKPI(
        kpi_id="budget_investment_funding",
        label="Investment vs Target",
        value=act_inv if any(r.actual_investment is not None for r in rows) else None,
        format=MetricFormat.CURRENCY,
        subtitle=(
            "Underfunded"
            if latest.flags.is_investment_underfunded
            else f"Rule: {latest.rule_investment_pct:.1f}%"
            if latest.rule_investment_pct is not None
            else "Funded on Target"
        ),
        source_table="gold.forecast_budget_variance",
        as_of_date=as_of,
        drill_route="/household",
        available=any(r.actual_investment is not None for r in rows),
        tooltip=f"Canonical Actual_Investment vs Budget_Investment.{overlay_tip}",
        breakups=(
            OverviewBreakupItem(label="Target", value=bud_inv if bud_inv else None),
            OverviewBreakupItem(label="Variance", value=inv_var),
            OverviewBreakupItem(
                label="Rule %",
                value=(
                    latest.rule_investment_pct / 100.0
                    if latest.rule_investment_pct is not None
                    else None
                ),
                format=MetricFormat.PERCENT,
            ),
        ),
    )
    em_card = OverviewKPI(
        kpi_id="budget_emergency_runway",
        label="Emergency Runway",
        value=latest.runway_months,
        format=MetricFormat.NUMBER,
        unit_suffix=" mos",
        subtitle=(
            f"Target: {latest.target_runway_months:.1f} mos"
            if latest.target_runway_months is not None
            else "Liquid core coverage"
        ),
        source_table="gold.forecast_budget_variance",
        as_of_date=as_of,
        drill_route="/household",
        available=latest.runway_months is not None,
        tooltip="Canonical Emergency_Fund_Runway_Months and Emergency_Fund_Gap.",
        breakups=(
            OverviewBreakupItem(label="Reserve", value=latest.emergency_actual),
            OverviewBreakupItem(label="Target", value=latest.emergency_target),
            OverviewBreakupItem(label="Gap", value=latest.emergency_gap),
        ),
    )
    return (inc_card, core_card, nc_card, inv_card, em_card)
