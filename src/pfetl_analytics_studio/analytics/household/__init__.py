"""Household analytics domain: income, expense, budget, cashflow, and transactions.

Owns
----
- `HouseholdAnalytics` facade service and all household snapshot/row DTOs.
- Subpackages for `income`, `expense`, `budget`, `cashflow`, and `transactions`.

Does not own
------------
- Cross-domain coercion or capability probes (`analytics.shared`).
- NiceGUI household page components (`pages/household.py`, `pages/household_transactions.py`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.household.models import (
    BudgetHealthFlags,
    BudgetMonthlyPoint,
    CashflowActivityPoint,
    ExpenseAccountMixPoint,
    ExpenseCategoryRow,
    ExpenseGroupRow,
    ExpenseHeatmapData,
    ExpenseMonthlyPoint,
    ExpenseTransactionPage,
    ExpenseTransactionRow,
    HouseholdBudgetSnapshot,
    HouseholdCashflowSnapshot,
    HouseholdExpenseSnapshot,
    HouseholdIncomeSnapshot,
    HouseholdTransactionDetail,
    HouseholdTransactionPage,
    HouseholdTransactionQuery,
    HouseholdTransactionRow,
    HouseholdTransactionSummary,
    IncomeAccountMixPoint,
    IncomeCategoryRow,
    IncomeGroupRow,
    IncomeMonthlyPoint,
    IncomeTaxabilitySummary,
    IncomeTransactionPage,
    IncomeTransactionRow,
    TransferTransactionPage,
    TransferTransactionRow,
    TxAccountPoint,
    TxDailyPoint,
)
from pfetl_analytics_studio.analytics.household.service import HouseholdAnalytics

__all__ = [
    "BudgetHealthFlags",
    "BudgetMonthlyPoint",
    "CashflowActivityPoint",
    "ExpenseAccountMixPoint",
    "ExpenseCategoryRow",
    "ExpenseGroupRow",
    "ExpenseHeatmapData",
    "ExpenseMonthlyPoint",
    "ExpenseTransactionPage",
    "ExpenseTransactionRow",
    "HouseholdAnalytics",
    "HouseholdBudgetSnapshot",
    "HouseholdCashflowSnapshot",
    "HouseholdExpenseSnapshot",
    "HouseholdIncomeSnapshot",
    "HouseholdTransactionDetail",
    "HouseholdTransactionPage",
    "HouseholdTransactionQuery",
    "HouseholdTransactionRow",
    "HouseholdTransactionSummary",
    "IncomeAccountMixPoint",
    "IncomeCategoryRow",
    "IncomeGroupRow",
    "IncomeMonthlyPoint",
    "IncomeTaxabilitySummary",
    "IncomeTransactionPage",
    "IncomeTransactionRow",
    "TransferTransactionPage",
    "TransferTransactionRow",
    "TxAccountPoint",
    "TxDailyPoint",
]
