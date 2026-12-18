# 09 — Reports Workspace & 15 Built-in Templates (Exact UI Order)

**Route:** `/reports` (`route_id: reports`)  
**Current Page Title:** `Reports`  
**Current Page Description:** `Prebuilt and custom multi-format PDF, XLSX, CSV, and chart reports`  
**Source Files:** `src/pfetl_analytics_studio/pages/reports.py`, `src/pfetl_analytics_studio/pages/report_editor_ui.py`, `src/pfetl_analytics_studio/reports/templates/*.py`

> Templates below are listed in the **exact gallery display order** returned by `DEFAULT_REPORT_REGISTRY.list_definitions()`.

---

## 1. Page Tabs (Exact Order)

| UI Order | `tab_id` | Current Label | New Order | New Label |
|---:|---|---|---:|---|
| 1 | `builtin` | `Built-in Templates ({len(builtins)})` | | |
| 2 | `custom` | `Custom Reports ({len(saved_reports)})` | | |

---

## 2. Built-in Report Templates (Exact Gallery Order)

| UI Order | `report_id` | Current Name | Block Count | New Order | New Name |
|---:|---|---|---:|---:|---|
| 1 | `cashflow_budget_review` | Cashflow & Budget Review | 13 | | |
| 2 | `data_health_operations` | Data Health & PFETL Operations | 14 | | |
| 3 | `expense_lifestyle_review` | Expense & Lifestyle Review | 13 | | |
| 4 | `fire_planning_review` | FIRE & Planning Review | 13 | | |
| 5 | `financial_year_review` | Financial Year Review | 15 | | |
| 6 | `income_resilience_review` | Income Resilience Review | 13 | | |
| 7 | `investment_performance_benchmark` | Investment Performance & Benchmark | 13 | | |
| 8 | `investment_tax_harvesting` | Investment Tax & Harvesting | 13 | | |
| 9 | `monthly_financial_review` | Monthly Financial Review | 19 | | |
| 10 | `multi_currency_exposure_review` | Multi-Currency Exposure Review | 11 | | |
| 11 | `net_worth_wealth_attribution` | Net Worth & Wealth Attribution | 12 | | |
| 12 | `portfolio_review` | Portfolio Review | 16 | | |
| 13 | `run_forensic` | Run Forensic Report | 12 | | |
| 14 | `source_evidence_change` | Source Evidence & Change Report | 12 | | |
| 15 | `tax_position_review` | Tax Position Review | 14 | | |

---

## 3. Template Block Breakdown (Exact Render Order per Template)

### 1. `cashflow_budget_review`
1. `KPIGroupBlock` `cf_kpis` — `Budget & Cashflow KPIs` (`cashflow.kpis`)
2. `ChartBlock` `cf_budget_chart` — `Budget Target vs Actual` (`cashflow.budget_vs_actual_chart`)
3. `ChartBlock` `cf_waterfall_chart` — `Cashflow Activity Bridge` (`cashflow.activity_waterfall_chart`)
4. `ChartBlock` `cf_income_expense_trend` — `Monthly Income, Expense & Net Cashflow Trend` (`monthly.income_expense_cashflow_chart`)
5. `TableBlock` `cf_health_tbl` — `Monthly Budget Health & Runway` (`cashflow.monthly_health_table`)
6. `TableBlock` `cf_stmt_tbl` — `Cashflow Statement & Reconciliation` (`cashflow.statement_table`)

### 2. `data_health_operations`
1. `KPIGroupBlock` `ops_kpis` — `Operational Health Headline` (`ops.health_kpis`)
2. `ChartBlock` `ops_run_trend` — `Run Duration & Snapshot Change Trend` (`ops.run_trend_chart`)
3. `ChartBlock` `ops_sync_chart` — `Sync Outcome Breakdown` (`ops.sync_outcome_chart`)
4. `ChartBlock` `ops_wh_chart` — `Warehouse Contract Health by Layer` (`ops.warehouse_health_chart`)
5. `ChartBlock` `ops_status_matrix_chart` — `Run Status x Commit State Matrix` (`ops.status_matrix_chart`)
6. `ChartBlock` `ops_top_tables_chart` — `Top Warehouse Tables by Row Count` (`ops.top_tables_chart`)
7. `TableBlock` `ops_runs_table` — `Recent Runs, Sync Outcomes & Snapshot Markers` (`ops.run_sync_table`)
8. `TableBlock` `ops_health_summary` — `Warehouse, Provider, Failure-Domain & Simulation Health` (`ops.providers_failures_table`)

### 3. `expense_lifestyle_review`
1. `KPIGroupBlock` `exp_kpis` — `Expense & Lifestyle KPIs` (`expense.kpis`)
2. `ChartBlock` `exp_trend_chart` — `Core vs Non-Core & Inflation-Adjusted Core Trend` (`expense.core_vs_real_trend_chart`)
3. `ChartBlock` `exp_cat_chart` — `Top 10 Expense Categories` (`expense.category_contribution_chart`)
4. `ChartBlock` `exp_income_compare_chart` — `Monthly Income vs Expense Trajectory` (`monthly.income_expense_cashflow_chart`)
5. `TableBlock` `exp_cat_tbl` — `Expense Category Breakdown` (`expense.category_table`)
6. `TableBlock` `exp_tx_tbl` — `Bounded Expense Transactions Appendix` (`expense.top_transactions_table`)

### 4. `fire_planning_review`
1. `KPIGroupBlock` `fire_kpis` — `FIRE Targets & Probability KPIs` (`fire.kpis`)
2. `ChartBlock` `fire_chart` — `FI Coverage & Success Probability Trajectory` (`fire.trajectory_chart`)
3. `ChartBlock` `fire_corpus_targets_chart` — `FI Corpus Targets vs Current Wealth` (`fire.corpus_targets_chart`)
4. `ChartBlock` `fire_gap_coverage_chart` — `FI Corpus Gap & Coverage %` (`fire.gap_coverage_chart`)
5. `ChartBlock` `fire_mc_band_chart` — `Monte Carlo Months to FI (P10 / P50 / P90)` (`fire.mc_band_chart`)
6. `ChartBlock` `fire_runway_chart` — `Portfolio Runway Comparison (Months)` (`fire.runway_chart`)
7. `ChartBlock` `fire_savings_rate_chart` — `Savings Rate vs Required & SWR` (`fire.savings_rate_chart`)
8. `TableBlock` `fire_sim_tbl` — `Simulation Provenance & Reproducibility Fingerprints` (`fire.simulation_provenance_table`)

### 5. `financial_year_review`
1. `KPIGroupBlock` `fy_kpis` — `FY Headline Metrics` (`fy.headline_kpis`)
2. `ChartBlock` `fy_mix_chart` — `FY Income & Expense Category Mix` (`fy.income_expense_mix_chart`)
3. `ChartBlock` `fy_nw_trend` — `FY Net Worth & Savings Flow` (`overview.net_worth_trend`)
4. `ChartBlock` `fy_cashflow_trend` — `FY Monthly Income, Expense & Net Cashflow` (`monthly.income_expense_cashflow_chart`)
5. `ChartBlock` `fy_alloc_donut` — `FY Portfolio Asset Class Allocation` (`monthly.alloc_donut_chart`)
6. `ChartBlock` `fy_tax_comp_chart` — `FY Tax Breakdown by Income Head` (`tax_pos.head_breakdown_chart`)
7. `TableBlock` `fy_cashflow_tbl` — `FY Cashflow Statement & Reconciliation` (`fy.cashflow_statement_table`)
8. `TableBlock` `fy_tax_tbl` — `Indicative FY Tax Position` (`fy.tax_position_table`)

### 6. `income_resilience_review`
1. `KPIGroupBlock` `inc_kpis` — `Income Resilience KPIs` (`income.kpis`)
2. `ChartBlock` `inc_trend_chart` — `Active vs Passive Income & Trailing 3M Average` (`income.active_vs_passive_trend_chart`)
3. `ChartBlock` `inc_cat_chart` — `Top 10 Income Streams` (`income.category_composition_chart`)
4. `ChartBlock` `inc_cashflow_compare_chart` — `Monthly Income vs Expense Coverage` (`monthly.income_expense_cashflow_chart`)
5. `TableBlock` `inc_cat_tbl` — `Income Category Breakdown` (`income.category_table`)
6. `TableBlock` `inc_tx_tbl` — `Bounded Income Transactions Appendix` (`income.top_transactions_table`)

### 7. `investment_performance_benchmark`
1. `KPIGroupBlock` `perf_kpis` — `Performance & Drawdown KPIs` (`performance.kpis`)
2. `ChartBlock` `perf_xirr_chart` — `Portfolio XIRR vs Benchmark XIRR` (`performance.xirr_vs_benchmark_chart`)
3. `ChartBlock` `perf_pnl_chart` — `Asset P&L vs Forex P&L Decomposition` (`performance.asset_vs_fx_pnl_chart`)
4. `ChartBlock` `perf_drawdown_chart` — `Historical Max Drawdown` (`performance.drawdown_chart`)
5. `ChartBlock` `perf_alpha_trend_chart` — `Active Alpha Trend (vs Benchmark)` (`performance.alpha_trend_chart`)
6. `ChartBlock` `perf_segment_alpha_chart` — `Segment XIRR vs Benchmark by Asset Class` (`performance.segment_alpha_chart`)
7. `TableBlock` `perf_isin_tbl` — `ISIN Performance & Benchmark Table` (`performance.isin_table`)

### 8. `investment_tax_harvesting`
1. `KPIGroupBlock` `tax_inv_kpis` — `Investment Tax & Harvesting KPIs (Indicative)` (`tax_inv.kpis`)
2. `ChartBlock` `tax_inv_chart` — `Top Harvestable Loss Lots (Indicative)` (`tax_inv.harvest_chart`)
3. `ChartBlock` `tax_inv_realized_fy_chart` — `Realized LTCG vs STCG P&L by FY` (`tax_inv.realized_fy_chart`)
4. `ChartBlock` `tax_inv_holding_split_chart` — `LTCG vs STCG Market Value Split` (`tax_inv.holding_split_chart`)
5. `ChartBlock` `tax_inv_maturing_chart` — `STCG Lots Maturing to LTCG (<= 90 Days)` (`tax_inv.maturing_ltcg_chart`)
6. `TableBlock` `tax_inv_lots` — `Harvestable & Maturing Lots` (`tax_inv.harvest_lots_table`)
7. `TableBlock` `tax_inv_events` — `Realized & Canonical Tax Events` (`tax_inv.realized_events_table`)

### 9. `monthly_financial_review`
1. `KPIGroupBlock` `monthly_health` — `Data Health & Freshness` (`monthly.data_health_kpis`)
2. `KPIGroupBlock` `monthly_headline_kpis` — `Headline Wealth, Cashflow & Portfolio KPIs` (`overview.kpis`)
3. `ChartBlock` `monthly_attribution_chart` — `Net Worth Attribution Bridge` (`monthly.attribution_waterfall`)
4. `ChartBlock` `monthly_cashflow_chart` — `Income, Expense & Net Cashflow Trajectory` (`monthly.income_expense_cashflow_chart`)
5. `TableBlock` `monthly_budget_table` — `Budget Variance & Cashflow Reconciliation` (`monthly.budget_cashflow_table`)
6. `KPIGroupBlock` `monthly_secondary_kpis` — `Portfolio, Indicative Tax & FIRE Summary` (`monthly.portfolio_tax_fire_kpis`)
7. `ChartBlock` `monthly_expense_breakup_chart` — `Top Expense Categories` (`monthly.expense_breakup_chart`)
8. `ChartBlock` `monthly_alloc_donut_chart` — `Portfolio Asset Class Allocation` (`monthly.alloc_donut_chart`)
9. `ChartBlock` `monthly_portfolio_xirr_chart` — `Portfolio Valuation & XIRR vs Benchmark` (`monthly.portfolio_xirr_chart`)
10. `ChartBlock` `monthly_fire_traj_chart` — `FIRE Coverage & Monte Carlo Success Trend` (`monthly.fire_traj_chart`)
11. `TableBlock` `monthly_asset_mix` — `Asset Class Allocation & Performance` (`monthly.asset_class_mix_table`)

### 10. `multi_currency_exposure_review`
1. `KPIGroupBlock` `fx_kpis` — `Multi-Currency Exposure KPIs` (`currency.kpis`)
2. `ChartBlock` `fx_chart` — `Currency Allocation (Base Value)` (`currency.exposure_chart`)
3. `ChartBlock` `fx_impact_chart` — `Local vs Base XIRR & FX Impact` (`currency.fx_impact_chart`)
4. `TableBlock` `fx_currency_tbl` — `Currency Base vs Local & FX XIRR Impact` (`currency.fx_breakdown_table`)
5. `TableBlock` `fx_country_tbl` — `Country Base vs Local & FX Impact` (`currency.country_breakdown_table`)

### 11. `net_worth_wealth_attribution`
1. `KPIGroupBlock` `wealth_kpi_group` — `Wealth, Liquidity & Drawdown KPIs` (`wealth.kpis`)
2. `ChartBlock` `wealth_book_market` — `Book vs Market Net Worth & Liquid Assets` (`wealth.book_vs_market_chart`)
3. `ChartBlock` `wealth_attribution_bridge` — `Net Worth Attribution Bridge` (`monthly.attribution_waterfall`)
4. `ChartBlock` `wealth_asset_split_chart` — `Asset Group Allocation (Market vs Book)` (`wealth.asset_split_chart`)
5. `ChartBlock` `wealth_cum_return_chart` — `Cumulative Savings vs Market Return` (`wealth.cum_return_chart`)
6. `TableBlock` `wealth_asset_tbl` — `Asset Subcategory Contribution, Asset P&L & FX P&L` (`wealth.asset_subcategory_table`)

### 12. `portfolio_review`
1. `KPIGroupBlock` `port_kpis` — `Portfolio Headline KPIs` (`portfolio.kpis`)
2. `ChartBlock` `port_class_chart` — `Asset Class Allocation` (`portfolio.class_allocation_chart`)
3. `ChartBlock` `port_sector_chart` — `Top 10 Sector Allocation` (`portfolio.sector_allocation_chart`)
4. `ChartBlock` `port_top_holdings_chart` — `Top 12 Holdings by Market Value` (`portfolio.top_holdings_chart`)
5. `ChartBlock` `port_class_drift_chart` — `Asset Class Drift: Actual vs Target Weight %` (`portfolio.class_drift_chart`)
6. `ChartBlock` `port_gainers_losers_chart` — `Top Unrealized Gainers vs Losers` (`portfolio.gainers_losers_chart`)
7. `ChartBlock` `port_pnl_decomp_chart` — `Asset vs Forex P&L Decomposition` (`portfolio.pnl_decomp_chart`)
8. `TableBlock` `port_holdings_tbl` — `Holdings Allocation, Drift & Harvesting` (`portfolio.holdings_drift_table`)
9. `TableBlock` `port_conc_tbl` — `Concentration & Diversification` (`portfolio.concentration_table`)

### 13. `run_forensic`
1. `KPIGroupBlock` `forensic_kpis` — `Run Forensic Headline` (`forensic.kpis`)
2. `ChartBlock` `forensic_sev_chart` — `Event Counts by Severity & Outcome` (`forensic.severity_outcome_chart`)
3. `ChartBlock` `forensic_stage_chart` — `Stage Timeline & Rows Emitted` (`forensic.stage_timeline_chart`)
4. `ChartBlock` `forensic_slow_chart` — `Slow Emitted Operations (duration_ms)` (`forensic.slow_ops_chart`)
5. `ChartBlock` `forensic_workers_chart` — `Forensic Worker Activity Breakdown` (`forensic.workers_chart`)
6. `TableBlock` `forensic_lineage_table` — `Parent-Child Operation Lineage & Failures` (`forensic.lineage_failures_table`)
7. `TableBlock` `forensic_appendix_table` — `Bounded Forensic Events Appendix (Sequence Ordered)` (`forensic.events_appendix_table`)

### 14. `source_evidence_change`
1. `KPIGroupBlock` `evidence_kpis` — `Source Evidence Headline` (`evidence.kpis`)
2. `ChartBlock` `evidence_cat_chart` — `Source Registry by Category` (`evidence.category_freshness_chart`)
3. `ChartBlock` `evidence_events_chart` — `Artifact Change & Convergence Breakdown` (`evidence.artifact_events_chart`)
4. `ChartBlock` `evidence_freshness_chart` — `Source File Freshness Timeline` (`evidence.freshness_timeline_chart`)
5. `TableBlock` `evidence_events_table` — `Artifact Lifecycle, Hash & Convergence Events` (`evidence.artifact_events_table`)
6. `TableBlock` `evidence_payload_table` — `Source Registry & Retained-Payload Availability (Metadata Only)` (`evidence.payload_availability_table`)

### 15. `tax_position_review`
1. `KPIGroupBlock` `tax_pos_kpis` — `FY Tax Position & Completeness (Indicative)` (`tax_pos.kpis`)
2. `ChartBlock` `tax_pos_chart` — `Income Head & Sub-Head Tax Breakdown` (`tax_pos.head_breakdown_chart`)
3. `ChartBlock` `tax_pos_fy_trend_chart` — `Multi-FY Tax & Income Trend` (`tax_pos.fy_trend_chart`)
4. `ChartBlock` `tax_pos_comp_donut_chart` — `FY Tax Composition` (`tax_pos.comp_donut_chart`)
5. `ChartBlock` `tax_pos_recon_bridge_chart` — `Ledger vs Quant Reconciliation Bridge` (`tax_pos.recon_bridge_chart`)
6. `ChartBlock` `tax_pos_readiness_chart` — `Event Readiness by Sub-Head` (`tax_pos.readiness_chart`)
7. `TableBlock` `tax_pos_recon_tbl` — `Ledger-vs-Quant Tax Reconciliation & Exclusions` (`tax_pos.reconciliation_table`)
8. `TableBlock` `tax_pos_events_tbl` — `Canonical Tax Events Appendix` (`tax_inv.realized_events_table`)
