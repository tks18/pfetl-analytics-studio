"""Household income analytics queries.

Owns
----
- Gold SQL queries for income efficiency, budgets, monthly series, category breakdown,
  account/taxability mix, and income transaction paging.

Does not own
------------
- Household service orchestration (`analytics.household.service`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.household.income.queries import (
    query_income_account_mix_and_taxability,
    query_income_budget,
    query_income_category_breakdown,
    query_income_efficiency,
    query_income_monthly_series,
    query_income_transactions,
)

__all__ = [
    "query_income_account_mix_and_taxability",
    "query_income_budget",
    "query_income_category_breakdown",
    "query_income_efficiency",
    "query_income_monthly_series",
    "query_income_transactions",
]
