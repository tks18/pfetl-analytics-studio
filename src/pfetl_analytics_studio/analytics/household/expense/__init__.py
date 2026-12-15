"""Household expense analytics queries.

Owns
----
- Gold SQL queries for expense efficiency, real growth, monthly series, category breakdown,
  weekday heatmap, account mix, and expense transaction paging.

Does not own
------------
- Household service orchestration (`analytics.household.service`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.household.expense.queries import (
    query_expense_account_mix,
    query_expense_category_breakdown,
    query_expense_efficiency,
    query_expense_heatmap,
    query_expense_monthly_series,
    query_expense_real_growth,
    query_expense_transactions,
)

__all__ = [
    "query_expense_account_mix",
    "query_expense_category_breakdown",
    "query_expense_efficiency",
    "query_expense_heatmap",
    "query_expense_monthly_series",
    "query_expense_real_growth",
    "query_expense_transactions",
]
