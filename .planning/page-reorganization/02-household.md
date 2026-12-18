# 02 — Household Workspace (Exact UI Render Order)

**Route:** `/household` (`route_id: household`)  
**Current Page Title:** `Household`  
**Current Page Description:** `Income resilience, core/non-core expenses, budget variance, and cashflow`  
**Source Files:** `src/pfetl_analytics_studio/pages/household.py`, `pages/household_transactions.py`, `analytics/household.py`, `analytics/household_budget_cashflow_queries.py`

> Items below are listed in **exact top-to-bottom UI render order** per tab.

---

## Tabs (Exact Order)

| UI Order | `tab_id` | Current Label | Icon | New Order | New Label |
|---:|---|---|---|---:|---|
| 1 | `income` | Income | `payments` | | |
| 2 | `expense` | Expense | `receipt` | | |
| 3 | `budget` | Budget & Cashflow | `track_changes` | | |
| 4 | `transactions` | Transactions | `list_alt` | | |

---

## Tab 1: Income (`income`)

### Section 1.1: `Income Composition, Gross vs Deductions & Taxability` (KPI Strip 1)

| UI Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `income_total` | Total Net Income | CURRENCY | | | |
| 2 | `income_gross_deductions` | Gross vs Deductions | CURRENCY | | | |
| 3 | `income_active` | Active Income | CURRENCY | | | |
| 4 | `income_passive` | Passive Income | CURRENCY | | | |
| 5 | `income_budget` | Budget vs Actual Income | CURRENCY | | | |

### Section 1.2: `Resilience, Concentration & Cash Realization` (KPI Strip 2)

| UI Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 6 | `income_taxability` | Income Taxability Mix | PERCENT | | | |
| 7 | `income_active_dependency` | Active Dependency | PERCENT | | | |
| 8 | `income_concentration` | Source Concentration | PERCENT | | | |
| 9 | `income_cash_mix` | Cash vs Non-Cash | CURRENCY | | | |

### Section 1.3: `Income Trends, Composition & Receiving Accounts` (`studio-chart-grid`, 2-column)

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_income_trend_figure` | Monthly Income & Trailing 3M Trend | Cash vs Non-Cash Income with 3M Avg & Budget Target (`{chart_window_label}`) | | | |
| 2 | `build_income_composition_figure` | Active vs Passive vs Non-Cash Flow | Income classification mix & Active Dependency % (`{chart_window_label}`) | | | |
| 3 | `build_income_category_bars_figure` | Category Breakdown & Salary Deductions | Top positive inflows and negative salary deductions (`{period_label}`) | | | |
| 4 | `build_income_ytd_figure` | Cumulative YTD Income Trajectory | Fiscal year-to-date cumulative income (`{chart_window_label}`) | | | |
| 5 | `build_passive_income_engine_figure` | Passive Income Engine | Monthly Dividends vs Interest & Core Expense Coverage % (`{chart_window_label}`) | | | |
| 6 | `build_income_sunburst_figure` | Income Hierarchy Sunburst | Active vs Passive vs Non-Cash → Group → Category (`{period_label}`) | | | |
| 7 | `build_income_account_mix_figure` | Receiving Account Mix | Silver income inflows by receiving bank/wallet/EPF account (`{period_label}`) | | | |
| 8 | `build_income_passive_gauge_figure` | Passive Income Milestone Gauge | Passive income share against 25% financial resilience target (`{chart_window_label}`) | | | |

### Section 1.4: Income Category Table & Silver Transaction Drill

---

## Tab 2: Expense (`expense`)

### Section 2.1: `Expense Composition, Core vs Non-Core & Real Inflation-Adjusted Spend` (KPI Strip 1)

| UI Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `expense_total` | Total Expense | CURRENCY | | | |
| 2 | `expense_core` | Core Essentials | CURRENCY | | | |
| 3 | `expense_non_core` | Non-Core & Lifestyle | CURRENCY | | | |
| 4 | `expense_cash_mix` | Cash vs Non-Cash Spend | CURRENCY | | | |
| 5 | `expense_real_growth` | Real Core Growth | PERCENT | | | |

### Section 2.2: `Burn Rate, Spend Concentration & Funding Sources` (KPI Strip 2)

| UI Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 6 | `expense_fixed_variable` | Fixed vs Variable Mix | PERCENT | | | |
| 7 | `expense_to_nw` | Expense / Net Worth | PERCENT | | | |
| 8 | `expense_concentration` | Spend Concentration | PERCENT | | | |
| 9 | `expense_funding_source` | Top Funding Source | PERCENT | | | |

### Section 2.3: `Expense Trends, Real Core Growth & Amortization Split` (`studio-chart-grid`, 2-column)

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_expense_core_trend_figure` | Core vs Non-Core & Trailing 3M Trend | Monthly Core vs Non-Core stacked spend with 3M rolling average (`{chart_window_label}`) | | | |
| 2 | `build_expense_real_vs_nominal_figure` | Nominal vs Inflation-Adjusted Core Spend | Canonical real core expense & Real Core Growth % (`{chart_window_label}`) | | | |
| 3 | `build_expense_cash_vs_noncash_figure` | Cash Outflows vs Non-Cash Amortizations | Bank/card cash spend vs asset amortizations & depreciations (`{chart_window_label}`) | | | |
| 4 | `build_expense_sunburst_figure` | Lifestyle Spend Sunburst (Core / Fixed / Group) | Core vs Non-Core → Fixed vs Variable → Category Group (`{period_label}`) | | | |
| 5 | `build_expense_treemap_figure` | Expense Group Hierarchy (Treemap) | Expense Group → Category composition (`{period_label}`) | | | |
| 6 | `build_expense_category_bars_figure` | Top Expense Categories (Click to Drill) | Core vs Non-Core category ranking (`{period_label}`) | | | |
| 7 | `build_expense_account_mix_figure` | Payment & Funding Account Mix | Silver expense outflows by bank, credit card, or amortization pool (`{period_label}`) | | | |
| 8 | `build_expense_core_gauge_figure` | Core Essentials Budget Share Gauge | Core vs Non-Core spend share against 60% structural guideline (`{chart_window_label}`) | | | |
| 9 | `build_expense_heatmap_figure` | Spend Intensity Heatmap (Month × Expense Group) | Monthly spend pattern across top expense groups (`{chart_window_label}`) | | | |

### Section 2.4: `Expense Categories & Interactive Transaction Drill`

---

## Tab 3: Budget & Cashflow (`budget`)

### Section 3.1: Budget Health Ribbon (`_render_budget_health_ribbon`)

### Section 3.2: `BUDGET TARGETS, RUNWAY & CASHFLOW RECONCILIATION` (KPI Strips)

**Budget KPIs:**

| UI Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `budget_actual_income` | Actual vs Budget Income | CURRENCY | | | |
| 2 | `budget_core_spend` | Core Expense vs Target | CURRENCY | | | |
| 3 | `budget_non_core_spend` | Non-Core vs Target | CURRENCY | | | |
| 4 | `budget_investment_funding` | Investment vs Target | CURRENCY | | | |
| 5 | `budget_emergency_runway` | Emergency Runway | NUMBER | | | |

**Cashflow KPIs:**

| UI Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `cashflow_operating` | Net Operating Cashflow | CURRENCY | | | |
| 2 | `cashflow_investing_financing` | Investing & Financing | CURRENCY | | | |
| 3 | `cashflow_reconciliation` | Cash Reconciliation | CURRENCY | | | |
| 4 | `cashflow_net_movement` | Net Cash Movement | CURRENCY | | | |

### Section 3.3: Period Target & Bridge Charts (Rendered before Transfer Drill)

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_budget_target_vs_actual_figure` | Budget Target vs Actual (Period) | Canonical Gold targets vs actual Income, Core, Non-Core, and Investments | | | |
| 2 | `build_cashflow_waterfall_figure` | Cashflow Statement Bridge | Opening Cash → Operating / Investing / Financing / Transfers → Closing Cash | | | |

### Section 3.4: `Silver Transfer Drill (silver.fact_transfer_transactions)`

### Section 3.5: Allocation, Cashflow Activity, Runway & Health Charts

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 3 | `build_budget_flow_sankey_figure` | Income → Budget Allocation Sankey | How `{period_label}` income flows into Core, Non-Core, Investments & Surplus | | | |
| 4 | `build_budget_allocation_trend_figure` | Monthly Budget Allocation & Target Trend | Core, Non-Core, and Investment actuals vs rule target lines | | | |
| 5 | `build_cashflow_activity_trend_figure` | Cashflow Activity Breakdown (Click Bar to Drill) | Operating, Investing, Financing & Internal Transfers (transfers excluded from P&L) | | | |
| 6 | `build_emergency_runway_figure` | Emergency Fund Reserve & Runway | Liquid reserve vs target and months of core expense coverage | | | |
| 7 | `build_budget_health_heatmap_figure` | Monthly Budget & Cashflow Health Matrix | Overspend, underfunded investment, income volatility, and reconciliation flags | | | |

### Section 3.6: Tables
1. `Monthly Budget Variance Rollup (gold.forecast_budget_variance)`
2. `Cashflow Activity Statement (gold.cashflow_activity_summary)`

---

## Tab 4: Transactions (`transactions`)

### Section 4.1: KPI Strip (`pages/household_transactions.py`)

| UI Order | Current Title | Current Subtitle | New Order | New Title | New Subtitle |
|---:|---|---|---:|---|---|
| 1 | Matching Transactions | Unified Silver ledger across all kinds | | | |
| 2 | Income vs Expense | Net income minus expense in matching slice | | | |
| 3 | Transfer Pool Volume | Gross transfer legs (excluded from P&L) | | | |

### Section 4.2: Charts (`studio-chart-grid`)

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_tx_kind_volume_figure` | Volume by Kind | Matching Income, Expense & Transfer totals | | | |
| 2 | `build_tx_account_breakdown_figure` | Top Accounts by Volume | Top 10 accounts in matching transaction slice | | | |
| 3 | `build_tx_daily_activity_figure` | Daily Activity Timeline | Daily Income, Expense & Transfer cashflows | | | |

### Section 4.3: Unified Transactions Table, CSV Export & Detail Dialog
