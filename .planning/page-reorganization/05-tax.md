# 05 — Tax Workspace

**Route:** `/tax` (`route_id: tax`)  
**Current Page Title:** `Tax`  
**Current Page Description:** `Financial-year tax position, reconciliation, and harvesting exposure`  
**Source Files:** `src/pfetl_analytics_studio/pages/tax.py`, `src/pfetl_analytics_studio/analytics/tax_queries.py`

---

## 1. Tabs (Current Order)

| Order | `tab_id` | Current Label | Icon | New Order | New Label |
|---:|---|---|---|---:|---|
| 1 | `overview` | FY Overview & Exposure | `account_balance` | | |
| 2 | `breakdown` | Income Head Breakdown | `category` | | |
| 3 | `reconciliation` | Reconciliation & Audit | `fact_check` | | |
| 4 | `events` | Tax Events & Harvesting | `receipt_long` | | |

---

## 2. Tab 1: FY Overview & Exposure (`overview`)

### KPI Strip (`summary.kpis` from `analytics/tax_queries.py`)

| Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `tax_net_payable` | Indicative Net Tax Payable | CURRENCY | | | |
| 2 | `tax_total_liability` | Total Indicative Tax Liability | CURRENCY | | | |
| 3 | `tax_credits` | Total Tax Credits (TDS) | CURRENCY | | | |
| 4 | `tax_ledger_income` | Total Ledger Income | CURRENCY | | | |
| 5 | `tax_inv_gain_loss` | Investment Realized Gain/Loss | CURRENCY | | | |
| 6 | `tax_est_ledger` | Est. Ledger Tax | CURRENCY | | | |
| 7 | `tax_est_investment` | Est. Investment Tax | CURRENCY | | | |
| 8 | `tax_net_exposure` | Indicative Net Exposure | CURRENCY | | | |
| 9 | `tax_event_readiness` | Tax Events Readiness | INTEGER | | | |

### Charts

| Order | Builder | Current Title | Source | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_tax_waterfall_figure` | FY `{active_fy}` Tax Liability to Net Payable Waterfall | `gold.tax_financial_year_summary` | | | |
| 2 | `build_tax_multi_fy_liability_figure` | Multi-FY Gross Tax vs Credits & Effective Rate | `gold.tax_financial_year_summary` | | | |
| 3 | `build_tax_fy_trend_figure` | Multi-FY Tax & Income Trend | `gold.tax_financial_year_summary` | | | |
| 4 | `build_tax_composition_donut_figure` | FY `{active_fy}` Tax Composition | `gold.tax_financial_year_summary` | | | |
| 5 | `build_tax_indicative_exposure_figure` | FY `{active_fy}` Indicative Exposure & Savings | `gold.tax_financial_year_summary` | | | |
| 6 | `build_tax_fy_readiness_figure` | Multi-FY Tax Event Readiness | `gold.tax_financial_year_summary` | | | |

---

## 3. Tab 2: Income Head Breakdown (`breakdown`)

### KPI Strip (`pages/tax.py`)

| Order | Current Title | Current Subtitle | New Order | New Title | New Subtitle |
|---:|---|---|---:|---|---|
| 1 | Filtered Event Amount | `{len(cur_rows)} sub-head rows · {tot_ev} events` | | | |
| 2 | Total Estimated Tax | Aggregated across filtered sub-heads | | | |
| 3 | Effective Tax Rate | Estimated Tax / Positive Event Amount | | | |
| 4 | Top Income Head | `Amount: {top_head_amt}` | | | |
| 5 | Top Tax Sub-Head | `Est. Tax: {top_sub_row.estimated_tax_inr}` | | | |
| 6 | Estimate Coverage | `Complete` or `{tot_miss} missing estimates` | | | |

### Charts

| Order | Builder | Current Title | Source | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_tax_head_sankey_figure` | FY `{fy}` Tax Flow Sankey (Source → Head → Tax) | `gold.tax_income_breakdown` | | | |
| 2 | `build_tax_head_rate_quadrant_figure` | FY `{fy}` Effective Tax Rate vs Income Share Quadrant | `gold.tax_income_breakdown` | | | |
| 3 | `build_tax_breakdown_yoy_figure` | FY `{fy}` vs Prior FY `{prior_fy}` by Income Head | `gold.tax_income_breakdown` | | | |
| 4 | `build_tax_head_breakdown_figure` | FY `{fy}` Tax Sub-Head Breakdown | `gold.tax_income_breakdown` | | | |
| 5 | `build_tax_effective_rate_figure` | FY `{fy}` Effective Tax Rate by Sub-Head | `gold.tax_income_breakdown` | | | |
| 6 | `build_tax_source_type_figure` | FY `{fy}` Tax by Source Type | `gold.tax_income_breakdown` | | | |

---

## 4. Tab 3: Reconciliation & Audit (`reconciliation`)

### KPI Strip (`pages/tax.py`)

| Order | Current Title | Current Subtitle | New Order | New Title | New Subtitle |
|---:|---|---|---:|---|---|
| 1 | Total Tax Liability | Reconciled across all sub-heads | | | |
| 2 | Net Tax Payable | Gross liability net of TDS/credits | | | |
| 3 | Total Tax Credits (TDS) | `{tot_cred_ev} tax credit events` | | | |
| 4 | Ledger vs Quant Base | Ledger tax events vs Quant realized P&L | | | |
| 5 | Excluded Amounts | Non-taxable & investment ledger exclusions | | | |
| 6 | Sub-Head Completeness | Sub-heads with complete tax estimates | | | |

### Charts

| Order | Builder | Current Title | Source | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_tax_recon_liability_figure` | FY `{fy}` Tax Liability vs Credits vs Net Payable | `gold.tax_reconciliation` | | | |
| 2 | `build_tax_recon_yoy_figure` | FY `{fy}` vs Prior FY `{prior_fy}` Tax Liability | `gold.tax_reconciliation` | | | |
| 3 | `build_tax_recon_bridge_figure` | FY `{fy}` Ledger vs Quant Bridge | `gold.tax_reconciliation` | | | |
| 4 | `build_tax_completeness_figure` | FY `{fy}` Event Readiness by Sub-Head | `gold.tax_reconciliation` | | | |

---

## 5. Tab 4: Tax Events & Harvesting (`events`)

### KPI Strip (`pages/tax.py`)

| Order | Current Title | Current Subtitle | New Order | New Title | New Subtitle |
|---:|---|---|---:|---|---|
| 1 | Canonical Tax Events | `FY {fy} event-level tax ledger` | | | |
| 2 | Event Estimated Tax | Sum of event-level tax estimates | | | |
| 3 | Harvestable Loss Lots | `Maturing ≤90d to LTCG: {len(mat_lots)} lots` | | | |

### Charts

| Order | Builder | Current Title | Source | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_tax_events_timeline_figure` | FY `{fy}` Monthly Tax Events | `silver.fact_tax_events` | | | |
| 2 | `build_tax_events_subhead_figure` | FY `{fy}` Top Sub-Heads by Amount & Tax | `silver.fact_tax_events` | | | |
| 3 | `build_tax_events_status_source_figure` | FY `{fy}` Status & Source Breakdown | `silver.fact_tax_events` | | | |
| 4 | `build_tax_events_cumulative_figure` | FY `{fy}` Cumulative Tax vs Credits Trajectory | `silver.fact_tax_events` | | | |
| 5 | `build_tax_harvesting_exposure_figure` | Harvestable Loss vs Est. Tax Savings (Top Lots) | `silver.fact_investment_lot_analytics` | | | |
| 6 | `build_tax_harvesting_holding_figure` | Harvesting Exposure by Holding Type & LTCG Maturity | `silver.fact_investment_lot_analytics` | | | |
