# 06 — FIRE Workspace

**Route:** `/fire` (`route_id: fire`)  
**Current Page Title:** `FIRE`  
**Current Page Description:** `Financial independence targets, runway trajectories, and simulations`  
**Source Files:** `src/pfetl_analytics_studio/pages/fire.py`, `src/pfetl_analytics_studio/analytics/fire_queries.py`

---

## 1. Tabs (Current Order)

| Order | `tab_id` | Current Label | Icon | New Order | New Label |
|---:|---|---|---|---:|---|
| 1 | `trajectory` | FI Trajectory & Targets | `trending_up` | | |
| 2 | `runway` | Runway, Savings & Velocity | `speed` | | |
| 3 | `provenance` | Simulation Provenance & Rules | `verified` | | |

---

## 2. Page-Level KPI Strip (`snap.kpis` — rendered above tabs)

| Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `fire_target_today` | Target FI Corpus (Today) | CURRENCY | | | |
| 2 | `fire_implied_wealth` | Current Wealth (FIRE Base) | CURRENCY | | | |
| 3 | `fire_coverage` | FI Coverage % | PERCENT | | | |
| 4 | `fire_gap` | FI Corpus Gap | CURRENCY | | | |
| 5 | `fire_years_p50` | `Years to FI (P50: {proj_str})` | NUMBER | | | |
| 6 | `fire_probability` | Success Probability % | PERCENT | | | |
| 7 | `fire_runway_p50` | Post-Retire Runway (P50) | NUMBER | | | |
| 8 | `fire_avg_income` | Monthly Income (Latest) | CURRENCY | | | |
| 9 | `fire_avg_spend` | Trailing 12M Avg Spend | CURRENCY | | | |
| 10 | `fire_avg_savings` | Trailing 12M Avg Savings | CURRENCY | | | |
| 11 | `fire_wealth_velocity` | Wealth Velocity (Monthly) | CURRENCY | | | |
| 12 | `fire_terminal_p50` | Terminal Wealth (P50 Nominal) | CURRENCY | | | |

---

## 3. Tab 1: FI Trajectory & Targets (`trajectory`)

### Canonical Charts

| Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_fire_milestones_gauge_figure` | FI Milestones Progress Gauge | Lean FI (purple) → Coast FI (blue) → 100% Target FI (green) progress | | | |
| 2 | `build_fire_corpus_targets_figure` | FI Corpus Targets vs Current Wealth | Target FI, Coast FI, Lean FI, and FIRE-base net worth progression | | | |
| 3 | `build_fire_gap_coverage_figure` | FI Corpus Gap & Coverage % | Remaining corpus gap (bars) and coverage ratio (line) | | | |
| 4 | `build_fire_monte_carlo_band_figure` | Monte Carlo Months to FI (P10 / P50 / P90) | Stochastic completion horizon envelope vs linear projection | | | |
| 5 | `build_fire_probability_trend_figure` | Monte Carlo Success Probability | Simulated trajectory success rate against 85% comfort floor | | | |
| 6 | `build_fire_future_terminal_figure` | Terminal Wealth (P50) vs Future Nominal Target | Median end-of-horizon corpus compared with inflation-adjusted FI target | | | |
| 7 | `build_fire_horizon_years_figure` | Years to FI (P50) & Monthly Gap Delta | Projected horizon in years paired with monthly FI gap compression | | | |

### Interactive Sensitivity Sandbox KPIs & Chart

| Order | Current Title | Current Subtitle | New Order | New Title | New Subtitle |
|---:|---|---|---:|---|---|
| 1 | Scenario Target FI | `Canonical: {base_target}` | | | |
| 2 | Scenario FI Coverage | `Canonical: {cov_ratio}` | | | |
| 3 | Scenario Linear Months to FI | `Monthly savings: {monthly_contrib}` | | | |
| 4 | Scenario Retirement Runway | `Canonical Linear: {base_runway}` | | | |

| Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_fire_scenario_projection_figure` | `Scenario vs Canonical Trajectory ({scen_horizon // 12}-Year Arithmetic Preview)` | Compares baseline compounding against your interactive sensitivity levers | | | |

---

## 4. Tab 2: Runway, Savings & Velocity (`runway`)

| Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_fire_runway_comparison_figure` | Portfolio Runway Comparison (Months) | Linear vs Base (P50) vs Stressed (P10) survival horizon | | | |
| 2 | `build_fire_savings_rate_figure` | Savings Rate vs Required & SWR | Actual vs required savings rate and implied withdrawal rate | | | |
| 3 | `build_fire_spend_vs_savings_figure` | Trailing Spend vs Savings Engine | 6M and 12M rolling spend compared with savings capacity | | | |
| 4 | `build_fire_velocity_accel_figure` | Wealth Velocity & 3Y Real CAGR | Monthly wealth velocity paired with FI velocity and 3Y real CAGR | | | |
| 5 | `build_fire_income_vs_spend_figure` | Monthly Income vs Trailing Spend | Total & cash income inputs compared against trailing 12M spend | | | |
| 6 | `build_fire_acceleration_cagr_figure` | Wealth Acceleration & Assumed Real Return | Month-over-month velocity change paired with real return assumption | | | |

---

## 5. Tab 3: Simulation Provenance & Rules (`provenance`)
- Simulation Provenance & Fingerprints Table
- FinancialRules Snapshot Cards
