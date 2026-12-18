# 04 — Investments Workspace

**Route:** `/investments` (`route_id: investments`)  
**Current Page Title:** `Investments`  
**Current Page Description:** `Allocation, XIRR performance, benchmarks, FX, lots, and reconciliation`  
**Source Files:** `src/pfetl_analytics_studio/pages/investments.py`, `pages/investments_evidence.py`, `analytics/investments_queries.py`, `analytics/investments_evidence_queries.py`

---

## 1. Tabs (Current Order)

| Order | `tab_id` | Current Label | Icon | New Order | New Label |
|---:|---|---|---|---:|---|
| 1 | `overview` | Overview & Allocation | `pie_chart` | | |
| 2 | `performance` | Performance & Benchmarks | `show_chart` | | |
| 3 | `lots` | Lot Explorer | `inventory_2` | | |
| 4 | `realized` | Realized & Reconciliation | `fact_check` | | |
| 5 | `evidence` | Market Evidence | `candlestick_chart` | | |

---

## 2. Tab 1: Overview & Allocation (`overview`)

### KPI Strip

| Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `inv_current_value` | Portfolio Market Value *(or Filtered Market Value)* | CURRENCY | | | |
| 2 | `inv_xirr` | Portfolio XIRR *(or Selected XIRR)* | PERCENT | | | |
| 3 | `inv_tax_if_sold` | Indicative Tax If Sold | CURRENCY | | | |
| 4 | `inv_unrealized_pl` | Unrealized P&L *(or Filtered Unrealized P&L)* | CURRENCY | | | |
| 5 | `inv_after_tax_xirr` | After-Tax XIRR | PERCENT | | | |
| 6 | `inv_concentration_rebalance` | Concentration & Rebalance | NUMBER | | | |
| 7 | `inv_invested_value` | Invested Capital *(or Filtered Invested Capital)* | CURRENCY | | | |
| 8 | `inv_fx_pnl` | FX Translation P&L *(or Filtered FX Translation P&L)* | CURRENCY | | | |
| 9 | `inv_risk_concentration` | Max Drawdown | PERCENT | | | |

### Charts

| Order | Builder | Current Title | New Order | New Title | New Subtitle / Info |
|---:|---|---|---:|---|---|
| 1 | `build_inv_alpha_gauge_figure` | Portfolio XIRR vs Benchmark Gauge | | | |
| 2 | `build_inv_currency_sector_sunburst_figure` | Currency × Class × Sector Sunburst | | | |
| 3 | `build_inv_allocation_treemap_figure` | Allocation by `{effective_label}` | | | |
| 4 | `build_inv_allocation_bars_figure` | Invested vs Current (`{effective_label}`) | | | |
| 5 | `build_inv_class_drift_figure` | Weight % vs XIRR % (`{effective_label}`) | | | |
| 6 | `build_inv_pnl_decomposition_figure` | P&L Decomposition (`{effective_label}`) | | | |
| 7 | `build_inv_holdings_top_figure` | Top Holdings by Market Value | | | |
| 8 | `build_inv_risk_return_scatter_figure` | Risk-Return Scatter (Weight % vs XIRR %) | | | |
| 9 | `build_inv_class_target_drift_figure` | Class Drift: Actual vs Target Weight % | | | |
| 10 | `build_inv_gainers_losers_figure` | Top Unrealized Gainers vs Losers | | | |
| 11 | `build_inv_tax_harvest_figure` | Tax-Loss Harvesting Candidates | | | |
| 12 | `build_inv_active_alpha_figure` | Active Alpha by Holding (vs Benchmark) | | | |
| 13 | `build_inv_ltcg_maturity_ladder_figure` | Portfolio LTCG Maturity Ladder | | | |
| 14 | `build_inv_tax_if_sold_figure` | Unrealized Tax If Sold (LTCG vs STCG) | | | |
| 15 | `build_inv_isin_history_figure` | Monthly Book vs Market Value *(in Instrument Detail Dialog)* | | | |

---

## 3. Tab 2: Performance & Benchmarks (`performance`)

### KPI Strip

| Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `perf_laggards` | Benchmark Laggards | INTEGER | | | |
| 2 | `perf_fy_realized_net` | FY Realized Net P&L | CURRENCY | | | |
| 3 | `perf_ltcg_eligible` | LTCG Mature % | PERCENT | | | |
| 4 | `perf_abs_return` | Absolute Return % | PERCENT | | | |
| 5 | `perf_xirr` | Portfolio XIRR | PERCENT | | | |
| 6 | `perf_after_tax_xirr` | After-Tax XIRR | PERCENT | | | |
| 7 | `perf_bm_xirr` | Benchmark XIRR | PERCENT | | | |
| 8 | `perf_active_return` | Active Alpha | PERCENT | | | |
| 9 | `perf_max_drawdown` | Max Drawdown | PERCENT | | | |
| 10 | `perf_asset_pnl` | Asset Price P&L | CURRENCY | | | |
| 11 | `perf_fx_pnl` | Forex P&L & Contribution | CURRENCY | | | |
| 12 | `perf_hhi` | Concentration (HHI) | NUMBER | | | |

### Charts

| Order | Builder | Current Title | New Order | New Title | New Subtitle / Info |
|---:|---|---|---:|---|---|
| 1 | `build_inv_perf_xirr_vs_bm_figure` | Portfolio XIRR vs Benchmark XIRR | | | |
| 2 | `build_inv_perf_asset_vs_fx_pnl_figure` | Asset P&L vs Forex P&L | | | |
| 3 | `build_inv_perf_drawdown_figure` | Historical Max Drawdown | | | |
| 4 | `build_inv_perf_segment_alpha_figure` | Segment XIRR vs Benchmark (`{dim_label}`) | | | |
| 5 | `build_inv_perf_fx_impact_figure` | Country / Currency FX Impact | | | |
| 6 | `build_inv_perf_concentration_figure` | Portfolio Concentration Ladder | | | |
| 7 | `build_inv_perf_alpha_trend_figure` | Active Alpha Trend (vs Benchmark) | | | |
| 8 | `build_inv_perf_risk_return_quadrant_figure` | Risk-Adjusted Return (XIRR % vs Max Drawdown %) | | | |

---

## 4. Tab 3: Lot Explorer (`lots`)

### KPI Strip

| Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `lot_total_count` | Active Lots | INTEGER | | | |
| 2 | `lot_buy_value` | Lot Cost Basis | CURRENCY | | | |
| 3 | `lot_close_value` | Lot Market Value | CURRENCY | | | |
| 4 | `lot_unrealized_pl` | Lot Unrealized P&L | CURRENCY | | | |
| 5 | `lot_ltcg_value` | LTCG Market Value | CURRENCY | | | |
| 6 | `lot_tax_if_sold` | Indicative Tax If Sold | CURRENCY | | | |
| 7 | `lot_harvest_loss` | Harvestable Loss Lots | INTEGER | | | |
| 8 | `lot_maturing_90d` | Maturing to LTCG (≤90d) | INTEGER | | | |
| 9 | `lot_lagging` | Benchmark Lagging Lots | INTEGER | | | |

### Charts

| Order | Builder | Current Title | New Order | New Title | New Subtitle / Info |
|---:|---|---|---:|---|---|
| 1 | `build_lot_ltcg_gauge_figure` | LTCG-Mature Portfolio Share Gauge | | | |
| 2 | `build_lot_harvest_priority_quadrant_figure` | Tax Harvesting Priority Quadrant (Days to LTCG vs P/L %) | | | |
| 3 | `build_lot_holding_type_split_figure` | LTCG vs STCG Market Value | | | |
| 4 | `build_lot_harvest_rec_figure` | Lots by Harvest Recommendation | | | |
| 5 | `build_lot_days_to_ltcg_figure` | STCG Lots Maturing to LTCG | | | |
| 6 | `build_lot_alpha_scatter_figure` | Lot Age vs XIRR % | | | |
| 7 | `build_lot_pre_vs_after_tax_figure` | Pre-Tax vs After-Tax P/L (Top 10 Lots) | | | |
| 8 | `build_lot_gain_loss_by_class_figure` | Lot Gain vs Loss by Asset Class | | | |

---

## 5. Tab 4: Realized & Reconciliation (`realized`)

### KPI Strip

| Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `real_proceeds` | Realized Sale Proceeds | CURRENCY | | | |
| 2 | `real_cost_basis` | Disposed Cost Basis | CURRENCY | | | |
| 3 | `real_net_pnl` | Net Realized Gain/Loss | CURRENCY | | | |
| 4 | `real_ltcg` | LTCG Realized P&L | CURRENCY | | | |
| 5 | `real_stcg` | STCG Realized P&L | CURRENCY | | | |
| 6 | `real_est_tax` | Estimated Realized Tax | CURRENCY | | | |
| 7 | `real_events_count` | Realized Events / Sales | INTEGER | | | |
| 8 | `recon_groups` | Reconciliation Groups | INTEGER | | | |
| 9 | `recon_cost_adj` | Net Cost Basis Adj. | CURRENCY | | | |

### Charts

| Order | Builder | Current Title | New Order | New Title | New Subtitle / Info |
|---:|---|---|---:|---|---|
| 1 | `build_inv_realized_fy_pnl_figure` | Realized LTCG vs STCG P&L by FY | | | |
| 2 | `build_inv_realized_tax_drag_figure` | Top 10 Disposals: Pre-Tax P&L vs Est. Tax | | | |
| 3 | `build_inv_realized_asset_vs_fx_figure` | Realized Asset vs Forex P&L by FY | | | |
| 4 | `build_inv_realized_tax_type_donut_figure` | Proceeds by Tax & Holding Type | | | |
| 5 | `build_inv_recon_adjustments_figure` | Reconciliation Cost Basis Adjustments | | | |
| 6 | `build_inv_recon_qty_bridge_figure` | Broker vs Reconstructed Quantity Bridge | | | |

---

## 6. Tab 5: Market Evidence (`evidence`)

### KPI Strip

| Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `ev_latest_price` | Latest Closing Price | CURRENCY | | | |
| 2 | `ev_latest_bm` | Latest Benchmark Close | NUMBER | | | |
| 3 | `ev_latest_fx` | Latest FX Rate | NUMBER | | | |
| 4 | `ev_obs_count` | Total Observations | INTEGER | | | |
| 5 | `ev_imputed_count` | Imputed Points | INTEGER | | | |
| 6 | `ev_gap_count` | Closure Gap Points | INTEGER | | | |

### Charts

| Order | Builder | Current Title | New Order | New Title | New Subtitle / Info |
|---:|---|---|---:|---|---|
| 1 | `build_inv_evidence_price_figure` | Instrument Closing Price & Provenance | | | |
| 2 | `build_inv_evidence_value_area_figure` | Instrument Market Value vs Cost Basis | | | |
| 3 | `build_inv_evidence_benchmark_figure` | Benchmark Close & Provenance | | | |
| 4 | `build_inv_evidence_fx_figure` | Daily FX Rate & Provenance | | | |
| 5 | `build_inv_evidence_normalized_index_figure` | Normalized Index (Base = 100): Instrument vs Benchmark | | | |
| 6 | `build_inv_evidence_provenance_bar_figure` | Observation Provenance (Observed vs Imputed vs Gap) | | | |
