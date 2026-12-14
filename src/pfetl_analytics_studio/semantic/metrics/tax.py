"""Tax foundational and Guided Explorer enrichment metrics."""

from __future__ import annotations

from pfetl_analytics_studio.semantic.metrics.contracts import (
    MetricAggregation,
    MetricFormat,
    MetricSpec,
    make_metric,
)

TAX_FOUNDATIONAL_METRICS: tuple[MetricSpec, ...] = (
    make_metric(
        "tax_indicative_net_exposure",
        "Indicative Net Tax Exposure",
        "tax_financial_year_summary",
        '"Indicative_Net_Tax_Exposure"',
        MetricAggregation.SUM,
        MetricFormat.CURRENCY,
        "INR",
        ("FY",),
        True,
        "Indicative net tax exposure summed safely across selected FY grain.",
    ),
)

TAX_ENRICHMENT_METRICS: tuple[MetricSpec, ...] = (
    make_metric(
        "tax_ledger_income",
        "Ledger Income",
        "tax_financial_year_summary",
        '"Total_Ledger_Income"',
        MetricAggregation.SUM,
        MetricFormat.CURRENCY,
        "base_currency",
        ("FY",),
        True,
        "Total taxable ledger income in the financial year.",
    ),
    make_metric(
        "tax_investment_gain_loss",
        "Investment Realized Gain/Loss",
        "tax_financial_year_summary",
        '"Total_Investment_Gain_Loss"',
        MetricAggregation.SUM,
        MetricFormat.CURRENCY,
        "base_currency",
        ("FY",),
        True,
        "Total realized investment gain/loss in the financial year.",
    ),
    make_metric(
        "tax_credits",
        "Tax Credits (TDS/TCS)",
        "tax_financial_year_summary",
        '"Total_Tax_Credits"',
        MetricAggregation.SUM,
        MetricFormat.CURRENCY,
        "base_currency",
        ("FY",),
        True,
        "Total tax credits recorded in the financial year.",
    ),
    make_metric(
        "tax_est_investment_tax",
        "Estimated Investment Tax",
        "tax_financial_year_summary",
        '"Total_Estimated_Investment_Tax"',
        MetricAggregation.SUM,
        MetricFormat.CURRENCY,
        "base_currency",
        ("FY",),
        True,
        "Estimated tax on realized investment disposals.",
    ),
    make_metric(
        "tax_est_ledger_tax",
        "Estimated Ledger Tax",
        "tax_financial_year_summary",
        '"Total_Estimated_Ledger_Tax"',
        MetricAggregation.SUM,
        MetricFormat.CURRENCY,
        "base_currency",
        ("FY",),
        True,
        "Estimated tax on ledger income streams.",
    ),
    make_metric(
        "tax_indicative_unrealized_liability",
        "Indicative Unrealized Tax",
        "tax_financial_year_summary",
        '"Indicative_Unrealized_Tax_Liability"',
        MetricAggregation.LATEST,
        MetricFormat.CURRENCY,
        "base_currency",
        ("FY",),
        False,
        "Point-in-time indicative tax on unrealized gains (non-additive).",
    ),
    make_metric(
        "tax_indicative_harvest_savings",
        "Indicative Harvest Savings",
        "tax_financial_year_summary",
        '"Indicative_Harvestable_Tax_Savings"',
        MetricAggregation.LATEST,
        MetricFormat.CURRENCY,
        "base_currency",
        ("FY",),
        False,
        "Point-in-time indicative tax savings from harvestable losses (non-additive).",
    ),
)

__all__ = ["TAX_FOUNDATIONAL_METRICS", "TAX_ENRICHMENT_METRICS"]
