# 01 — Overview Workspace (Exact UI Render Order)

**Route:** `/overview` (`route_id: overview`)  
**Current Page Title:** `Overview`  
**Current Page Description:** `Monthly financial cockpit, attribution bridge, and data-health strip`  
**Source Files:** `src/pfetl_analytics_studio/pages/overview.py`, `src/pfetl_analytics_studio/analytics/overview.py`

> Items below are listed in **exact top-to-bottom UI render order** as they appear on screen.

---

## Section 1: Overview Context Cards
- Active Run / Analytical Period / Global Filters summary cards (`_render_overview_context_cards`).

---

## Section 2: `Key Financial Highlights & Breakups` (Primary KPI Strip)

| UI Order | `kpi_id` | Current Label | Format | Target Strip | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---:|---|---|
| 1 | `market_net_worth` | Market Net Worth | CURRENCY | Primary | | | |
| 2 | `total_income` | Total Income *(or Filtered Income)* | CURRENCY | Primary | | | |
| 3 | `total_expense` | Total Expense *(or Filtered Expense)* | CURRENCY | Primary | | | |
| 4 | `net_cashflow` | Net Cashflow | CURRENCY | Primary | | | |
| 5 | `savings_rate` | Latest Monthly Savings Rate | PERCENT | Primary | | | |
| 6 | `net_investment_flow` | Capital Deployed (Net) | CURRENCY | Primary | | | |
| 7 | `portfolio_value` | Portfolio Value *(or Filtered Portfolio)* | CURRENCY | Primary | | | |
| 8 | `indicative_tax_exposure` | Total Indicative Tax | CURRENCY | Primary | | | |
| 9 | `fi_coverage` | FI Coverage | PERCENT | Primary | | | |

---

## Section 3: `Portfolio Alpha, Book-vs-Market, Wealth Origin & Pipeline Telemetry` (Secondary KPI Strip, compact)

| UI Order | `kpi_id` | Current Label | Format | Target Strip | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---:|---|---|
| 1 | `portfolio_xirr` | Portfolio XIRR & Alpha | PERCENT | Secondary | | | |
| 2 | `portfolio_hhi` | Concentration & LTCG | RATIO | Secondary | | | |
| 3 | `liquidity_runway` | Liquidity & Runway | NUMBER | Secondary | | | |
| 4 | `passive_coverage` | Passive / Core Cov. | PERCENT | Secondary | | | |
| 5 | `active_dependency` | Active Dependency | PERCENT | Secondary | | | |
| 6 | `foreign_exposure` | Foreign Currency Exposure | PERCENT | Secondary | | | |
| 7 | `book_vs_market` | Book vs Market Cushion | CURRENCY | Secondary | | | |
| 8 | `wealth_origin` | Wealth Origin & ATH | PERCENT | Secondary | | | |
| 9 | `liquid_illiquid_mix` | Liquid vs Illiquid | CURRENCY | Secondary | | | |

---

## Section 4: Net Worth Attribution Bridge (`_render_attribution_bridge`)
- Rendered directly below the Secondary KPI Strip (Opening Net Worth → Net Savings Flow → Market Return Flow → Residual → Closing Net Worth).

---

## Section 5: Top Flow & FI Readiness (`studio-chart-grid`, 2-column)

| UI Order | Layout | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---|---:|---|---|
| 1 | Grid 1, Col 1 | `build_sankey_figure` | Personal Money Flow Sankey | How your `{period_label}` income flows into Core, Non-Core & Retained Capital | | | |
| 2 | Grid 1, Col 2 | `build_gauge_bullet_figure` | Financial Independence Progress Gauge | Current FI Coverage against 100% Target with Monte Carlo success context | | | |

---

## Section 6: `Net Worth Split by Asset Group (Market vs Book)` (Full-width)

| UI Order | Layout | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---|---:|---|---|
| 3 | Full-width | `build_wealth_asset_split_figure` | Net Worth Split by Asset Group | Closing Market vs Book balance across wealth asset groups (including liabilities) | | | |

---

## Section 7: `Wealth, Cashflow & Portfolio Trends` (`studio-chart-grid`, 2-column)

| UI Order | Layout | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---|---:|---|---|
| 4 | Grid 2, Col 1 | `build_net_worth_attribution_figure` | Net Worth & Attribution | Market vs Book Net Worth decomposed into Net Savings & Market Return (`{chart_window_label}`) | | | |
| 5 | Grid 2, Col 2 | `build_cashflow_efficiency_figure` | Cashflow & Savings Flow | Monthly Income, Expense & Net Cashflow (`{chart_window_label}`) | | | |
| 6 | Grid 2, Col 1 | `build_portfolio_return_figure` | Portfolio Valuation & Return | Market Value vs Cost Basis and Portfolio vs Benchmark XIRR (`{chart_window_label}`) | | | |
| 7 | Grid 2, Col 2 | `build_fire_trajectory_figure` | FIRE Coverage & Simulation Probability | Current FI Coverage vs Monte Carlo Probability of Success (`{chart_window_label}`) | | | |

---

## Section 8: `Income & Expense Breakup, Capital Deployment & Asset Class Mix` (`studio-chart-grid`, 2-column)

| UI Order | Layout | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---|---:|---|---|
| 8 | Grid 3, Col 1 | `build_category_breakup_figure` | Income Breakup by Source | Top positive income categories across `{period_label}` | | | |
| 9 | Grid 3, Col 2 | `build_category_breakup_figure` | Expense Breakup by Group | Top expense groups (Core vs Non-Core, Fixed vs Variable) across `{period_label}` | | | |
| 10 | Grid 3, Col 1 | `build_deployment_flow_figure` | Capital Deployment vs Redemptions | Gross invested, redeemed & net investment flow (`{chart_window_label}`) | | | |
| 11 | Grid 3, Col 2 | `build_asset_class_mix_figure` | Asset Class Allocation & Alpha | Market Value, Portfolio Weight, XIRR & Active Return by Instrument Class | | | |

---

## Section 9: Data Health & Provenance Footer (`_render_health_footer`)
- Rendered at the bottom of the Overview page.
