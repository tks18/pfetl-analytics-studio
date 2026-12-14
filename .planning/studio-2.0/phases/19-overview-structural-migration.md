# Phase 19 - Overview Structural Migration

Status: **Implementation specification**
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**
Batch: **3 - Overview and Household**
Depends on: **Phase 18; Gate A passed**
Primary code ownership: **analytics/overview + presentation/pages/overview + visualization/domains/overview**
Change type: **behaviour-preserving structural migration**
Must preserve: **all useful Overview 1.2.4 analytics and route behaviour**

## 1. Objective

Migrate the Overview workspace into the Studio 2.0 architecture without changing its analytical meaning.

This phase is the structural runway for Phases 20-21. It must remove legacy page/chart/service coupling, eliminate internal dynamic typing in the migrated domain, and produce a clean Overview package that later enrichment can extend safely.

No new Overview KPI, chart, or analytical interpretation is introduced here unless required solely to preserve current behaviour under the new architecture.

## 2. Current-state analytical baseline

Overview 1.2.4 is already a dense monthly financial decision cockpit.

It currently exposes headline and secondary intelligence across:

- market net worth,
- book net worth and unrealized cushion,
- income,
- expense,
- net cashflow,
- savings rate,
- net investment flow / capital deployment,
- portfolio market value,
- indicative tax exposure,
- FI coverage,
- portfolio XIRR,
- benchmark/active return context,
- concentration / HHI,
- liquidity runway,
- foreign exposure,
- passive-income coverage,
- active-income dependency,
- PFETL run/compatibility health,
- book-vs-market,
- wealth-origin attribution,
- liquid/illiquid mix.

It also renders:

- period net-worth attribution bridge,
- personal money-flow Sankey,
- FI coverage gauge,
- wealth market-vs-book split,
- net-worth attribution trend,
- cashflow/savings trend,
- portfolio return trend,
- income and expense breakups,
- asset-class mix,
- deployment flow,
- FIRE trajectory,
- data-health/provenance footer.

The redesign must not lose any of these analytical questions.

## 3. Current structural baseline

Current responsibilities are spread across:

- `analytics/overview.py`,
- `analytics/overview_models.py`,
- `analytics/overview_queries.py`,
- `pages/overview.py`,
- generic/domain chart functions under current `ui/` modules.

Known structural issues include:

- `OverviewService` query orchestration mixed with KPI construction,
- internal query bundle using `dict[str, Any]`,
- page-local KPI formatting,
- page-local Sankey/gauge figure assembly,
- page-local health/provenance rendering,
- current chart builders returned through raw Plotly-compatible dictionaries,
- direct dependence on legacy UI modules.

## 4. Target package structure

Use the architecture established in Phases 02, 10, 11, 12 and 13.

Target:

~~~text
analytics/overview/
├── __init__.py
├── models.py
├── queries.py
├── service.py
├── selectors.py          # only if pure selection logic is required
└── builders.py           # analytical projection builders, not figures

visualization/domains/overview/
├── __init__.py
├── wealth.py
├── cashflow.py
├── portfolio.py
├── composition.py
└── fire.py

presentation/pages/overview/
├── __init__.py
├── page.py
├── highlights.py
├── flows.py
├── trends.py
├── composition.py
└── health.py
~~~

Do not create empty modules merely to match this tree. Each file must own a real responsibility.

## 5. Analytics ownership

### 5.1 `queries.py`

Own only data projections and row-to-DTO mapping.

Expected query families:

- core monthly flow/stock,
- wealth asset split,
- income breakup,
- expense breakup,
- cashflow efficiency,
- budget variance,
- portfolio period/latest,
- asset-class mix,
- tax FY summary,
- FIRE latest/history,
- health-supporting metadata if not already supplied through application context.

### 5.2 `service.py`

Own:

- period/filter orchestration,
- comparison resolution,
- snapshot assembly,
- cache interaction,
- analytical projection coordination.

It must not construct Plotly figures or NiceGUI components.

### 5.3 `builders.py`

If useful, own pure construction of analytical projections such as:

- KPI models,
- attribution summary,
- composition summaries.

These are financial presentation projections over authoritative Core values, not new financial methodology.

## 6. Typed-model requirements

Eliminate internal public `dict[str, Any]` bundles.

Replace query-result dictionaries with typed DTOs such as:

- `CoreMonthlyFlowSummary`,
- `CoreMonthlyStockSummary`,
- `CashflowEfficiencySummary`,
- `PortfolioOverviewSummary`,
- `TaxExposureSummary`,
- `OverviewHealthSummary`.

Exact names may differ, but every structure crossing query -> service must be typed.

## 7. Overview snapshot contract

Preserve the current `OverviewSnapshot` concept.

The migrated snapshot must contain typed collections for:

- primary KPIs,
- secondary KPIs,
- attribution bridge,
- net-worth series,
- cashflow series,
- portfolio series,
- income breakup,
- expense breakup,
- wealth split,
- asset-class mix,
- FIRE series,
- run/provenance health,
- comparison label/state,
- currency,
- selected period,
- diagnostics/state.

No raw DB row should be exposed.

## 8. State contract

Preserve explicit states:

- `ready`,
- `no_run`,
- `locked`,
- `empty`,
- `failed` if introduced by shared presentation contract.

Do not collapse these into generic empty state.

## 9. Filter semantics

Overview must preserve current global filter behaviour.

At minimum the structural migration must continue to respect the semantic filter fields currently supported by:

- income breakups,
- expense breakups,
- portfolio allocation/exposure.

If one KPI cannot legally respect a filter due to source grain, the snapshot/view model must mark that explicitly rather than silently applying inconsistent logic.

## 10. Period semantics

Preserve the distinction between:

- additive period flow,
- latest point-in-time stock,
- period-close portfolio value,
- latest available portfolio value,
- comparison period,
- partial month selection.

Point-in-time metrics must not be summed across the selected period.

## 11. Comparison semantics

Preserve:

- explicit comparison period when present,
- fallback MoM where current logic uses it,
- separate comparison labels.

No page-local comparison math.

## 12. Primary KPI retention inventory

The structural migration must retain current KPI IDs and meaning.

At minimum preserve:

- `market_net_worth`,
- `total_income`,
- `total_expense`,
- `net_cashflow`,
- `savings_rate`,
- `net_investment_flow`,
- `portfolio_value`,
- `indicative_tax_exposure`,
- `fi_coverage`.

## 13. Secondary KPI retention inventory

Preserve current secondary metrics including, where available:

- portfolio XIRR,
- active/benchmark return context,
- portfolio HHI,
- liquidity runway,
- foreign exposure,
- passive coverage,
- active dependency,
- latest PFETL run,
- book-vs-market,
- wealth origin,
- liquid/illiquid mix.

Do not rename stable IDs during this structural phase.

## 14. Current visual retention inventory

Every current Overview visual must be classified.

Required initial classification:

| Current visual | Phase 19 action |
|---|---|
| Net-worth attribution bridge | retain structurally |
| Money-flow Sankey | retain structurally |
| FI coverage gauge | retain structurally |
| Wealth split market vs book | retain structurally |
| Net-worth attribution trend | retain structurally |
| Cashflow/savings trend | retain structurally |
| Portfolio return trend | retain structurally |
| Income breakup | retain structurally |
| Expense breakup | retain structurally |
| Asset-class mix | retain structurally |
| Deployment flow | retain structurally |
| FIRE trajectory | retain structurally |
| Run-health/provenance strip | retain structurally |

Phases 20-21 may later improve or supersede representations.

## 15. Visualization migration

All Overview figure construction moves under `visualization/domains/overview`.

Rules:

- consume typed Overview DTOs/protocols,
- return the Phase 12/13 figure contract,
- no NiceGUI imports,
- use Phase 14 primitives where applicable.

The page must not build Sankey nodes, waterfall steps or gauge configuration inline after this phase.

## 16. Presentation migration

`presentation/pages/overview/page.py` becomes route-level composition only.

Expected high-level structure:

~~~text
render_overview_header
render_primary_highlights
render_secondary_diagnostics
render_period_attribution
render_money_flow_and_fire_progress
render_wealth_and_cashflow_trends
render_composition
render_health_and_provenance
~~~

The exact later layout changes in Phases 20-21.

## 17. KPI formatting migration

Remove page-local formatting duplication where Phase 15 components now own it.

KPI models supply:

- semantic value,
- metric format,
- comparison,
- status/completeness,
- methodology/source,
- drill target.

The component formats consistently.

## 18. Health/provenance migration

Current health footer logic must consume typed context/run-health models.

Presentation must not independently query Control Plane.

## 19. Query orchestration

Adopt Phase 18 snapshot/query orchestration.

Overview initial load should not query one source per visual.

The service should group queries into coherent source families.

## 20. Cache contract

Retain profile/run/period/filter-sensitive cache identity.

Change cache key version only if the snapshot contract changes.

Do not reuse a legacy key for a structurally different snapshot shape.

## 21. Route compatibility

`/overview` remains stable.

No saved navigation/bookmark break.

## 22. Documentation standard

Every new package and architecture-significant module follows PFETL Core convention:

- NumPy-style public API docstrings,
- `Owns` / `Does not own` blocks on packages and significant modules.

## 23. Testing matrix

### Parity

Verify pre/post migration equality for representative fixtures:

- market NW,
- income,
- expense,
- net cashflow,
- savings rate,
- portfolio value,
- XIRR,
- tax exposure,
- FI coverage,
- attribution bridge values.

### State

- no run,
- locked warehouse,
- empty period,
- ready period,
- partial period.

### Filter

- income filter,
- expense filter,
- portfolio filter.

### Visual

- all current Overview figures build from typed snapshot.

### Architecture

- page has no raw SQL,
- page has no Plotly construction,
- visualization has no NiceGUI import,
- analytics has no NiceGUI import.

## 24. Performance

Capture baseline query count and compare against migrated implementation.

The migration must not increase query count materially.

Use shared snapshots/cached source families.

## 25. Acceptance criteria

- [ ] Overview analytics package migrated;
- [ ] query/service/model boundaries explicit;
- [ ] internal query bundles typed;
- [ ] no public `dict[str, Any]`;
- [ ] all current KPI IDs preserved;
- [ ] all current useful visuals preserved;
- [ ] page-local Plotly construction removed;
- [ ] page-local generic KPI formatting removed;
- [ ] route remains stable;
- [ ] state semantics preserved;
- [ ] filter semantics preserved;
- [ ] period/comparison semantics preserved;
- [ ] cache semantics preserved;
- [ ] Overview page is composition-focused;
- [ ] Core-aligned documentation standard applied;
- [ ] parity tests pass;
- [ ] full quality gate passes.

## 26. Completion evidence

Provide:

- before/after package tree,
- KPI retention matrix,
- visual retention matrix,
- parity-test report,
- query-count comparison,
- typing-debt delta,
- architecture-audit output.

## 27. Non-goals

Do not materially redesign Overview analytics here.

Phase 19 builds the clean chassis. Phases 20-21 add the richer cockpit.
