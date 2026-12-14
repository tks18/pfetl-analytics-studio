# Phase 33 - Investment Allocation Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-4 focused engineering days (FED)**
Batch: **4 - Wealth and Investments**
Depends on: **Phase 32**
Primary analytical question: **Where is the portfolio allocated, how concentrated is it, and where has it drifted from target?**
Primary sources: **gold.investment_by_class/type/subtype/sector/industry/portfolio/geo/country/currency/isin, gold.investment_portfolio_summary**

## 1. Objective

Redesign Allocation into a comprehensive portfolio-structure workspace spanning hierarchy, weights, drift, concentration and holdings.

This phase must answer allocation questions across every useful segmentation Core already provides without creating a cluttered wall of separate charts.

## 2. Section order

~~~text
1. Portfolio Allocation KPIs
2. Allocation Hierarchy
3. Target Drift
4. Segment Rankings
5. Currency / Geography
6. Concentration Diagnostics
7. Holdings Table
8. Instrument Drill
~~~

## 3. KPI ALLOC-01: Portfolio Market Value

- authoritative current portfolio market value,
- currency,
- LATEST.

## 4. KPI ALLOC-02: Portfolio Book Value

- authoritative book/cost basis,
- currency.

## 5. KPI ALLOC-03: Unrealized P&L

- authoritative portfolio unrealized P&L,
- currency and percent if available.

## 6. KPI ALLOC-04: Number of Holdings

- count of eligible current ISIN holdings.

## 7. KPI ALLOC-05: Effective Holdings

- source from portfolio summary if available.
- Format count/ratio.
- Do not derive differently if Core already provides it.

## 8. KPI ALLOC-06: Portfolio HHI

- authoritative concentration index.
- Tooltip includes effective holdings and top holdings share.

## 9. KPI ALLOC-07: Largest Holding Weight

- max current ISIN weight.
- Percent.
- Drill to holding.

## 10. KPI ALLOC-08: Largest Asset-Class Drift

- max absolute target drift across classes when target weights exist.
- Percent points.
- If targets absent, render unavailable.

## 11. Allocation dimensions

Support user-selectable analytical dimension:

- Asset Class,
- Instrument Type,
- Subtype,
- Sector,
- Industry,
- Portfolio,
- Geography,
- Country,
- Currency.

Use stable `AllocationDimension`.

Do not duplicate one chart per dimension when one dimension-aware visual/table serves better.

## 12. Visual ALLOC-V01: Portfolio Hierarchy Treemap

Hierarchy:

- Asset Class
  -> Instrument Type
  -> Subtype
  -> Instrument / ISIN

Value:

- market value.

Color:

- unrealized P&L percent or semantic class palette.

Tooltip:

- value,
- weight,
- unrealized P&L,
- XIRR if available.

Do not include hierarchy levels with missing/unreliable dimension data.

## 13. Visual ALLOC-V02: Dimension Allocation Ranking

Chart type:

- horizontal bar.

Dimension:

- user-selected AllocationDimension.

x:

- market weight %.

Tooltip:

- market value,
- weight,
- book value,
- unrealized P&L,
- XIRR.

Sort descending weight.

## 14. Visual ALLOC-V03: Actual vs Target Drift

Chart type:

- grouped horizontal bars:
  - actual weight,
  - target weight.

Secondary drift marker/label:

- actual - target.

Only render for dimensions with target data.

## 15. Visual ALLOC-V04: Drift Diverging Bars

Alternative/companion:

- one horizontal diverging bar per class,
- x = drift percentage points,
- zero reference.

Use this when it communicates over/underweight more clearly than grouped bars.

The page should not show both V03 and V04 simultaneously unless they answer distinct needs. Preferred final layout uses V04 as primary drift visual and V03 in methodology/detail if needed.

## 16. Visual ALLOC-V05: Currency Allocation

Chart type:

- ranked bars by currency weight.

Tooltip:

- market value,
- share,
- asset P&L,
- FX P&L.

Base vs foreign semantic color.

## 17. Visual ALLOC-V06: Geography / Country Allocation

Preferred:

- ranked horizontal bars or treemap.

Do not introduce a geographic map unless country-level geography is complete and the map materially improves interpretation.

## 18. Visual ALLOC-V07: Sector / Industry Composition

Use:

- sunburst or treemap:
  - Sector -> Industry.

Value:

- market value.

This is justified hierarchy.

## 19. Visual ALLOC-V08: Top Holdings

Horizontal bars of top 10-15 holdings by market value.

Tooltip:

- name/ISIN,
- market value,
- portfolio weight,
- XIRR,
- unrealized P&L.

Click -> instrument detail.

## 20. Visual ALLOC-V09: Concentration Pareto

Descending holding weights + cumulative portfolio weight.

Reference:

- 50% / 80% cumulative lines if useful.

Purpose:

> How many holdings drive most portfolio value?

## 21. Visual ALLOC-V10: Allocation vs Return Context

Current builder `build_inv_class_drift_figure` combines weight and XIRR.

Replace with a more semantically honest scatter:

- x: weight,
- y: XIRR,
- point: segment.

This avoids comparing two differently scaled metrics as adjacent bars.

Title:

- "Allocation Weight vs Return".

## 22. Holdings table

Columns:

- instrument,
- ISIN,
- class,
- type,
- subtype,
- sector,
- country,
- currency,
- market value,
- book value,
- weight,
- target/drift where available,
- unrealized P&L,
- XIRR.

Use typed columns.

## 23. Instrument detail drill

Show:

- current valuation,
- classification,
- allocation weights,
- P&L,
- XIRR,
- target drift,
- history/evidence links.

Deep performance/evidence sections may delegate to later tabs.

## 24. Cross-filtering

Dimension chart selection filters holdings table locally.

Hierarchy node selection may filter table to selected branch.

Selection must be visible and resettable.

## 25. Target-weight semantics

Never infer a target from historical average or equal weighting.

Targets only come from authoritative Core/configured data.

Missing target = unavailable.

## 26. Information preservation

Map current builders:

- allocation treemap -> ALLOC-V01,
- allocation bars -> V02,
- class target drift -> V04,
- class weight vs XIRR -> V10,
- top holdings -> V08,
- currency/sector sunburst -> V05/V07,
- allocation table -> holdings/segment tables.

## 27. Performance

One current allocation snapshot should support most visuals.

Holdings table is bounded but can load full current portfolio if holdings count is reasonably small.

No separate query per segmentation visual if Gold segment marts can be queried in a bounded grouped batch/service.

## 28. Tests

- weights sum near 100% within expected scope,
- target drift,
- missing target,
- hierarchy value reconciliation,
- top holding sorting,
- dimension selection,
- currency allocation,
- local cross-filter.

## 29. Responsive layout

Wide desktop:
- hierarchy and target-drift views may render side by side when both remain legible,
- dimension ranking and concentration context may pair,
- holdings table spans full width.

Standard laptop:
- hierarchy receives a wider share than compact diagnostics,
- sector/industry and geography views stack when labels become dense.

Narrow layout:
- all allocation visuals stack,
- treemap/sunburst height increases,
- long category labels remain fully readable,
- holdings table scrolls horizontally,
- dimension selector remains visible and usable.

No allocation dimension or target-drift information is dropped for width.

## 30. Acceptance criteria

- [ ] allocation KPI set implemented;
- [ ] hierarchy treemap implemented;
- [ ] dimension ranking implemented;
- [ ] target drift implemented;
- [ ] currency allocation implemented;
- [ ] geography/country implemented;
- [ ] sector/industry hierarchy implemented;
- [ ] top holdings implemented;
- [ ] concentration Pareto implemented;
- [ ] weight-vs-return context implemented;
- [ ] holdings table implemented;
- [ ] instrument drill implemented;
- [ ] missing target remains unavailable;
- [ ] current allocation analytics preserved;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 31. Completion evidence

Provide:

- dimension/source matrix,
- target-weight source contract,
- old/new visual map,
- weight reconciliation tests,
- screenshots,
- query-count report.

## 32. Non-goals

Do not recommend target allocations or rebalance trades.

This phase explains actual and configured target structure.
