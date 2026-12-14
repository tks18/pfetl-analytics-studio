# Phase 28 - Wealth Structural Migration

Status: **Implementation specification**
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**
Batch: **4 - Wealth and Investments**
Depends on: **Phase 27**
Primary code ownership: **analytics/wealth + visualization/domains/wealth + presentation/pages/wealth**
Change type: **behaviour-preserving structural migration**
Must preserve: **all useful Wealth 1.2.4 analytics, filters, drill and report behaviour**

## 1. Objective

Migrate Wealth into the Studio 2.0 architecture before analytical enrichment.

This phase must preserve all current Wealth questions while eliminating legacy coupling to Overview helpers, raw dynamic query structures, page-local rendering logic, and old chart modules.

Phases 29-31 add richer Wealth intelligence. Phase 28 creates the clean substrate.

## 2. Current analytical baseline

Wealth 1.2.4 already exposes:

- book net worth,
- market net worth,
- total assets,
- liabilities,
- liquid assets,
- liquidity runway,
- debt-to-asset ratio,
- YoY market NW growth,
- real YoY NW growth,
- emergency coverage,
- foreign exposure,
- foreign currency invested value,
- asset P&L,
- FX P&L,
- investment book/market balances,
- investment XIRR,
- net savings flow,
- market return flow,
- attribution residual,
- asset market delta,
- asset group composition,
- currency exposure,
- asset-level growth/yield/drawdown,
- opening anchors,
- asset history.

Existing visual themes include approximately 16 charts across:

- net-worth trend,
- attribution,
- market-vs-book,
- liquidity/debt,
- asset-group mix,
- currency exposure,
- foreign exposure,
- P&L/FX,
- drawdown,
- organic yield/growth,
- asset history,
- real growth.

All useful questions are retained or explicitly superseded later.

## 3. Current structural baseline

Current files:

- `analytics/wealth.py`,
- `analytics/wealth_models.py`,
- `analytics/wealth_queries.py`,
- `pages/wealth.py`,
- `ui/charts_wealth.py`.

Known issues:

- Wealth service depends on Overview helpers for period/currency/health,
- query module imports Overview DTO helpers,
- `typing.Any` remains in query coercion,
- page and chart layers use legacy UI architecture,
- some current data aggregation is assembled inside service rather than explicit typed projections.

## 4. Target package structure

~~~text
analytics/wealth/
├── __init__.py
├── models.py
├── queries.py
├── service.py
├── attribution.py
└── selectors.py         # only if required

visualization/domains/wealth/
├── net_worth.py
├── attribution.py
├── allocation.py
├── liquidity.py
└── risk.py

presentation/pages/wealth/
├── __init__.py
├── page.py
├── net_worth.py
├── attribution.py
├── allocation.py
├── risk.py
└── detail.py
~~~

## 5. Shared-helper decoupling

Wealth must stop depending on Overview private/helper modules for:

- currency resolution,
- run health,
- chart-window helpers,
- table-existence helpers.

Move cross-domain capabilities into their proper shared/application/data/semantic location already established by earlier phases.

Overview and Wealth may both consume the shared contract.

Neither domain owns the other.

## 6. Wealth model contracts

Preserve/improve typed models equivalent to:

- `WealthMonthlyPoint`,
- `NetWorthAttributionSnapshot`,
- `AssetGroupMixRow`,
- `CurrencyExposureRow`,
- `WealthAssetRow`,
- `AssetBreakdownSnapshot`,
- `WealthSummarySnapshot`.

No model should use unbounded `Any`.

## 7. Query/service ownership

### Queries own

- monthly wealth series,
- asset breakdown,
- asset history,
- filtered asset aggregates,
- currency aggregation inputs.

### Service owns

- state handling,
- period/comparison selection,
- cache,
- snapshot assembly,
- typed currency/group aggregation,
- orchestration.

### Attribution module owns

Pure typed reconciliation:

~~~text
opening market assets
+ net savings flow
+ market return flow
+ attribution residual
= closing market assets / asset market delta relationship
~~~

No UI.

## 8. Attribution tolerance

Current implementation uses an absolute tolerance of 1.0 for reconciliation.

Phase 28 must:

- identify the authoritative tolerance used by Core/tests,
- preserve current behaviour if it is display-level,
- avoid inventing stricter accounting tolerance inside Studio.

The tolerance must be named and tested rather than embedded as a magic literal.

## 9. Period semantics

Preserve:

- additive flows over selected period,
- latest point-in-time stocks,
- partial-month awareness,
- explicit comparison-period use,
- previous observation fallback where current behaviour applies.

## 10. Filter semantics

Wealth filters currently include dimensions such as:

- asset ID,
- asset group,
- currency,
- liquid flag,
- cash-pool flag.

Preserve semantic filters and parameterization.

Filtered asset totals must not silently replace global market NW where the source grains are not identical; the KPI must state filtered scope.

## 11. Currency aggregation

Service-level aggregation by currency must become typed and explicit.

Required fields:

- book value,
- market value,
- asset P&L,
- FX P&L,
- share,
- asset count,
- foreign/local flag.

Unknown currency remains `Unclassified` or null according to semantic contract, not forced into base currency.

## 12. Visualization migration

Move all Wealth builders into `visualization/domains/wealth`.

Use Phase 14 primitives for:

- attribution waterfall,
- trend lines,
- hierarchy/composition,
- risk/drawdown,
- currency bars.

Return typed FigureSpec.

## 13. Presentation migration

`page.py` should read approximately:

~~~text
render_wealth_header
render_wealth_kpis
render_net_worth_section
render_attribution_section
render_allocation_liquidity_section
render_growth_risk_section
render_asset_detail
render_provenance
~~~

No raw Plotly dictionaries.

## 14. Current KPI preservation

Retain existing Wealth KPIs including, where available:

- market NW,
- book NW,
- liquid assets,
- liabilities,
- liquidity ratio/runway,
- debt-to-asset,
- YoY NW growth,
- real YoY growth,
- emergency coverage,
- foreign exposure,
- investment XIRR,
- unrealized P&L.

Phases 29-31 may reorganize them.

## 15. Current visual preservation

Before migration, inventory every Wealth chart builder and map each to:

- retained,
- moved,
- merged,
- superseded by later Phase 29-31 visual.

No current visual simply disappears during structural migration.

## 16. Report compatibility

Existing Wealth report templates must continue to consume the same analytical values.

Update imports to new service/visualization paths without creating report-specific calculation logic.

## 17. Performance

Preserve current bounded query pattern:

- monthly wealth series,
- current asset breakdown,
- comparison asset breakdown,
- asset history only on demand.

Do not query asset history for every asset during initial page load.

## 18. Testing matrix

- ready/no-run/locked/empty states,
- filtered assets,
- comparison period,
- partial month,
- currency aggregation,
- attribution reconciliation,
- market/book values,
- asset-history drill,
- report compatibility,
- route smoke.

## 19. Documentation

All packages and architecture-significant modules follow PFETL Core convention:

- NumPy public docstrings,
- `Owns` / `Does not own` blocks.

## 20. Acceptance criteria

- [ ] Wealth package migrated;
- [ ] Overview helper coupling removed;
- [ ] typed queries/services/models established;
- [ ] attribution logic isolated and tested;
- [ ] currency aggregation typed;
- [ ] all current KPIs preserved;
- [ ] all current visual questions preserved;
- [ ] page-local raw figures removed;
- [ ] reports still work;
- [ ] filters/period semantics preserved;
- [ ] asset history lazy/on-demand;
- [ ] no category-C typing suppressions;
- [ ] Core documentation convention applied;
- [ ] full quality gate passes.

## 21. Completion evidence

Provide:

- before/after package tree,
- helper-decoupling map,
- KPI/visual preservation matrix,
- attribution invariant tests,
- query-count comparison,
- typing-debt delta,
- report smoke result.

## 22. Non-goals

Do not enrich Wealth analytics here.

Phase 28 builds the typed Wealth foundation. Phases 29-31 redesign the analytical experience.
