# 03 — Wealth Workspace (Exact UI Render Order)

**Route:** `/wealth` (`route_id: wealth`)  
**Current Page Title:** `Wealth`  
**Current Page Description:** `Net worth balance sheet, liquidity runway, drawdown, and attribution`  
**Source Files:** `src/pfetl_analytics_studio/pages/wealth.py`, `src/pfetl_analytics_studio/analytics/wealth_queries.py`

> Items below are listed in **exact top-to-bottom UI render order** as they appear on screen.

---

## Section 1: `NET WORTH, BALANCE SHEET, LIQUIDITY & EXPOSURE` (KPI Strip)

| UI Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `wealth_book_nw` | Book Net Worth | CURRENCY | | | |
| 2 | `wealth_market_nw` | Market Net Worth | CURRENCY | | | |
| 3 | `wealth_total_assets` | Total Assets (Market) *(or Filtered Assets (Market))* | CURRENCY | | | |
| 4 | `wealth_liabilities` | Total Liabilities | CURRENCY | | | |
| 5 | `wealth_liquid_assets` | Liquid Assets (Market) | CURRENCY | | | |
| 6 | `wealth_liquidity_ratio` | Liquidity Ratio | NUMBER | | | |
| 7 | `wealth_debt_to_assets` | Debt / Assets | PERCENT | | | |
| 8 | `wealth_foreign_exposure` | Foreign Exposure | PERCENT | | | |
| 9 | `wealth_real_nw_growth` | YoY Real NW Growth | PERCENT | | | |

---

## Section 2: `1. Net Worth Trajectory & Attribution` (`studio-chart-grid`, 2-column)

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_wealth_nw_comparison_figure` | Book vs Market Net Worth | Separate cost-basis and mark-to-market trajectories (`{chart_window_label}`) | | | |
| 2 | `build_wealth_attribution_waterfall_figure` | Net Worth Attribution Bridge | Opening Market → Savings / Market Return / Residual → Closing (`{period_label}`) | | | |
| 3 | `build_wealth_attribution_trend_figure` | Monthly Net Worth Attribution Trend | Savings vs Market Return vs Residual (`{chart_window_label}`) | | | |
| 4 | `build_wealth_pnl_fx_figure` | Unrealized P&L, Asset P&L & Forex P&L | Cumulative price vs FX translation P&L (`{chart_window_label}`) | | | |

---

## Section 3: `2. Where Wealth Sits (Currency, Liquidity & Asset Hierarchy)` (`studio-chart-grid`, 2-column)

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 5 | `build_wealth_currency_sunburst_figure` | Currency × Liquidity × Group Sunburst | Interactive multi-ring hierarchy across INR/USD and Liquid/Illiquid buckets (`{period_label}`) | | | |
| 6 | `build_wealth_group_treemap_figure` | Asset Group & Subcategory Composition | Hierarchical mark-to-market wealth allocation (`{period_label}`) | | | |
| 7 | `build_wealth_liquid_vs_illiquid_figure` | Liquid vs Illiquid Market Wealth | Readily liquid vs illiquid asset split (`{chart_window_label}`) | | | |
| 8 | `build_wealth_liquidity_debt_figure` | Liquidity Runway, Debt Ratio & Real Growth | Months of core liquidity vs Debt/Asset % & real annual growth (`{chart_window_label}`) | | | |

---

## Section 4: `3. Risk, Drawdown & Organic Yield (Click Assets to Drill)` (`studio-chart-grid`, 2-column)

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 9 | `build_wealth_drawdown_figure` | Top Assets & Drawdown Severity | Color-coded by peak drawdown depth; click any bar to inspect (`{period_label}`) | | | |
| 10 | `build_wealth_organic_yield_quadrant_figure` | Organic Yield vs Drawdown Quadrant | Organic yield % vs drawdown from peak sized by market balance (`{period_label}`) | | | |
| 11 | `build_wealth_growth_drawdown_bubble_figure` | Asset Growth vs Drawdown Quadrant (Click to Drill) | YoY/MoM growth vs peak drawdown sized by market balance (`{period_label}`) | | | |
| 12 | `build_wealth_savings_vs_market_figure` | Cumulative Net Savings vs Market Balance (Click to Drill) | Contributed savings vs current market value for top assets (`{period_label}`) | | | |

---

## Section 5: `4. Foreign Currency Exposure & Investment Valuation` (`studio-chart-grid`, 2-column)

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 13 | `build_wealth_currency_donut_figure` | Foreign Currency Exposure Breakup | Base vs foreign currency wealth & FX P&L (`{period_label}`) | | | |
| 14 | `build_wealth_foreign_exposure_trend_figure` | Foreign Exposure Amount & Share % Trend | FX wealth value vs % of gross assets (`{chart_window_label}`) | | | |
| 15 | `build_wealth_foreign_pnl_figure` | Foreign Portfolio Cost vs Market & FX/Asset P&L | Non-INR cost basis, market value, and Asset vs Forex P&L (`{chart_window_label}`) | | | |
| 16 | `build_wealth_investment_book_vs_market_figure` | Investment Book vs Market & XIRR | Contributed capital vs market valuation & XIRR (`{chart_window_label}`) | | | |

---

## Section 6: Tables & Dialogs
1. `Currency Exposure Breakdown (Base vs Foreign)` Table
2. Asset Balance-Sheet & Contribution Table (click row → Asset Detail Dialog)
