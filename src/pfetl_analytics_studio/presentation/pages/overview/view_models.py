"""Presentation-only icon mapping, tone resolution, and KPI view-model adapters for Overview.

Owns
----
- KPI icon lookup (`KPI_ICONS`), tone mapping (`tone_from_name`), display formatting
  (`format_kpi_card_inputs`), and `to_kpi_view_model()`.

Does not own
------------
- Financial calculations, DuckDB queries, or analytical snapshot DTOs.
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics import OverviewKPI
from pfetl_analytics_studio.presentation.components import (
    BadgeTone,
    ComparisonViewModel,
    ComponentDensity,
    KpiViewModel,
    MethodologyInfo,
)
from pfetl_analytics_studio.semantic import MetricFormat
from pfetl_analytics_studio.ui import format_currency, format_metric_value, format_percent

KPI_ICONS: dict[str, str] = {
    "market_net_worth": "account_balance",
    "total_income": "payments",
    "total_expense": "receipt",
    "net_cashflow": "swap_vert",
    "savings_rate": "savings",
    "net_investment_flow": "moving",
    "portfolio_value": "trending_up",
    "indicative_tax_exposure": "receipt_long",
    "fi_coverage": "local_fire_department",
    "portfolio_xirr": "show_chart",
    "portfolio_hhi": "pie_chart",
    "liquidity_runway": "water_drop",
    "foreign_exposure": "currency_exchange",
    "passive_coverage": "autorenew",
    "active_dependency": "work_outline",
    "latest_pfetl_run": "engineering",
    "book_vs_market": "balance",
    "wealth_origin": "auto_graph",
    "liquid_illiquid_mix": "account_balance_wallet",
}


def tone_from_name(name: str) -> BadgeTone:
    """Map string tone label from ``OverviewKPI`` into ``BadgeTone``."""
    mapping = {
        "success": BadgeTone.SUCCESS,
        "warning": BadgeTone.WARNING,
        "error": BadgeTone.ERROR,
        "info": BadgeTone.INFO,
        "recovery": BadgeTone.RECOVERY,
    }
    return mapping.get(name, BadgeTone.NEUTRAL)


def format_kpi_card_inputs(
    kpi: OverviewKPI,
    currency_id: str,
) -> tuple[str, str | None, BadgeTone, str, tuple[tuple[str, str], ...]]:
    """Format headline metric, comparison delta pill, dark tooltip, and breakup pills."""
    if not kpi.available or kpi.value is None:
        val_str = "Unavailable"
        exact_note = "Data unavailable for current period/FY"
    else:
        val_str = format_metric_value(
            kpi.value,
            kpi.format,
            currency_id=currency_id,
            compact=True,
            unit_suffix=kpi.unit_suffix,
        )
        if kpi.format == MetricFormat.CURRENCY and isinstance(kpi.value, (int, float)):
            exact_note = f"Exact: {format_currency(float(kpi.value), currency_id, compact=False)}"
        else:
            exact_note = f"Value: {val_str}"

    delta_str: str | None = None
    delta_tone = BadgeTone.NEUTRAL
    if kpi.delta_value is not None:
        if kpi.delta_format == MetricFormat.CURRENCY:
            delta_str = format_currency(
                kpi.delta_value, currency_id, compact=True, signed=True, decimals=1
            )
        else:
            delta_str = format_percent(kpi.delta_value, decimals=1, signed=True)
        if kpi.delta_label:
            delta_str = f"{delta_str} {kpi.delta_label}"
        is_positive = kpi.delta_value >= 0
        delta_tone = (
            BadgeTone.SUCCESS if is_positive == kpi.delta_positive_is_good else BadgeTone.WARNING
        )

    formatted_breakups: list[tuple[str, str]] = []
    for item in kpi.breakups:
        if item.value is None:
            continue
        formatted_breakups.append(
            (
                item.label,
                format_metric_value(
                    item.value,
                    item.format,
                    currency_id=currency_id,
                    compact=True,
                    unit_suffix=item.unit_suffix,
                ),
            )
        )

    as_of_note = f"\nAs of: {kpi.as_of_date.isoformat()}" if kpi.as_of_date else ""
    tooltip = f"{kpi.tooltip}\n{exact_note}{as_of_note}"
    return val_str, delta_str, delta_tone, tooltip, tuple(formatted_breakups)


def to_kpi_view_model(
    kpi: OverviewKPI,
    currency_id: str,
    *,
    compact: bool = False,
) -> KpiViewModel:
    """Adapt an analytical ``OverviewKPI`` into a presentation ``KpiViewModel``."""
    val_str, delta_str, _delta_tone, tooltip, breakups = format_kpi_card_inputs(kpi, currency_id)
    comparison: ComparisonViewModel | None = None
    if kpi.delta_value is not None and delta_str is not None:
        is_positive = kpi.delta_value >= 0
        comparison = ComparisonViewModel(
            current_display=val_str,
            delta_absolute_display=delta_str,
            is_favorable=(is_positive == kpi.delta_positive_is_good),
        )
    progress = (
        float(kpi.value)
        if kpi.kpi_id == "fi_coverage" and isinstance(kpi.value, (int, float))
        else None
    )
    return KpiViewModel(
        kpi_id=kpi.kpi_id,
        label=kpi.label,
        formatted_value=val_str,
        format_semantic=kpi.format,
        subtitle=kpi.subtitle,
        comparison=comparison,
        status_label=kpi.status_badge,
        status_tone=tone_from_name(kpi.status_tone),
        available=kpi.available,
        methodology=MethodologyInfo(
            definition=tooltip.strip(),
            source_tables=(kpi.source_table,) if kpi.source_table else (),
            period_label=kpi.as_of_date.isoformat() if kpi.as_of_date else "",
        ),
        drill_route=kpi.drill_route,
        icon=KPI_ICONS.get(kpi.kpi_id, "insights"),
        density=ComponentDensity.COMPACT if compact else ComponentDensity.STANDARD,
        breakups=breakups,
        progress_fraction=progress,
    )


__all__ = ["KPI_ICONS", "format_kpi_card_inputs", "to_kpi_view_model", "tone_from_name"]
