# Phase 34 - Investment Performance Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-4 focused engineering days (FED)**
Batch: **4 - Wealth and Investments**
Depends on: **Phase 33**
Primary analytical question: **How is the portfolio performing relative to benchmark, and what portion of return comes from assets versus FX?**
Primary sources: **gold.investment_by_portfolio, gold.investment_by_isin, segment marts, authoritative benchmark/FX fields**

## 1. Objective

Build the investment performance workspace around time-weighted analytical context already produced by Core, especially XIRR, benchmark XIRR, active return, P&L decomposition and segment alpha.

Studio must not recalculate portfolio return methodology.

## 2. Section order

~~~text
1. Performance KPIs
2. Portfolio vs Benchmark Trend
3. Active Alpha
4. Asset vs FX P&L
5. Segment Performance
6. Winners / Laggards
7. Performance by Currency
8. Instrument Performance Table
9. Performance Methodology / Evidence Links
~~~

## 3. KPI PERF-01: Portfolio XIRR

- Source: authoritative portfolio XIRR.
- LATEST/non-additive.
- Percent.
- Null remains unavailable.
- Tooltip includes as-of date and current/latest-vs-period-close context.

## 4. KPI PERF-02: Benchmark XIRR

- authoritative benchmark XIRR.
- Percent.
- Null remains unavailable.

## 5. KPI PERF-03: Active Return / Alpha

- source: authoritative difference/active return where Core provides.
- If derived as portfolio XIRR - benchmark XIRR for display, document as presentation delta and only when both exist.
- Percentage points.

## 6. KPI PERF-04: Unrealized P&L

- currency.
- Current portfolio.

## 7. KPI PERF-05: Asset P&L

- authoritative asset component.
- Currency.

## 8. KPI PERF-06: FX P&L

- authoritative forex component.
- Currency.

## 9. KPI PERF-07: FX Share of P&L

Derived only when denominator is meaningful:

~~~text
FX P&L / total P&L
~~~

If total P&L near zero, unavailable.

## 10. KPI PERF-08: Best Segment Alpha

- max valid segment active return among supported segmentation.
- Show label + value.

## 11. KPI PERF-09: Worst Segment Alpha

- min valid segment active return.
- Show label + value.

## 12. Visual PERF-V01: Portfolio XIRR vs Benchmark

Chart type:

- two-line trend:
  - Portfolio XIRR,
  - Benchmark XIRR.

x:

- observation/month date.

y:

- percent.

Tooltip:

- portfolio,
- benchmark,
- active spread,
- market value if available.

No interpolation across missing benchmark observations unless Core marks data as carried/imputed.

## 13. Visual PERF-V02: Active Alpha Trend

Chart type:

- line or bars around zero.

y:

- active return in percentage points.

Reference:

- zero.

Positive/negative semantic colors.

## 14. Visual PERF-V03: Alpha Gauge / Bullet

Retain current alpha-gauge question but use a compact bullet rather than decorative gauge if unbounded.

Show:

- current active alpha,
- zero benchmark reference.

No arbitrary "excellent" bands.

## 15. Visual PERF-V04: Asset vs FX P&L Trend

Chart type:

- stacked monthly bars:
  - asset P&L,
  - FX P&L.

Purpose:

> Is portfolio performance coming from underlying securities or currency movement?

Tooltip:

- asset,
- FX,
- total P&L.

## 16. Visual PERF-V05: Segment Alpha Ranking

Dimension-selectable ranking:

- class,
- type,
- subtype,
- sector,
- industry,
- country,
- currency.

x:

- active return.

Tooltip:

- XIRR,
- benchmark XIRR,
- alpha,
- market weight.

Sort descending alpha.

## 17. Visual PERF-V06: Segment Performance Bubble

x:

- portfolio weight.

y:

- XIRR/active return.

Bubble:

- market value.

Color:

- active alpha.

This replaces any ambiguous grouped bars comparing weight and return on same axis.

## 18. Visual PERF-V07: Gainers / Losers

Retain current gainers/losers analytical question.

Preferred:

- diverging horizontal bars of unrealized P&L or return.

Select one primary measure and label it explicitly.

Do not mix currency P&L and percent return in one axis.

## 19. Visual PERF-V08: ISIN Performance History

On instrument selection:

- XIRR history,
- market value/book value,
- benchmark if applicable,
- P&L.

Loaded lazily for selected instrument.

## 20. Visual PERF-V09: Currency Performance

By currency:

- market value,
- asset P&L,
- FX P&L,
- XIRR where meaningful.

Preferred grouped/stacked bars.

## 21. Segment performance table

Columns:

- segment label,
- market value,
- weight,
- XIRR,
- benchmark XIRR,
- active return,
- unrealized P&L,
- asset P&L,
- FX P&L.

## 22. Benchmark semantics

Studio must distinguish:

- benchmark unavailable,
- benchmark incomplete,
- benchmark zero.

Do not substitute 0 for missing benchmark.

## 23. Local vs base return

If holdings expose local/base XIRR:

- label clearly,
- use local return only for instrument context,
- portfolio headline remains authoritative base-currency performance unless Core defines otherwise.

## 24. Period-close vs latest

If selected period ends before latest run:

- show period-close performance in primary period analysis,
- optionally show "Latest" compact context separately.

Do not overwrite historical-period fidelity with current values.

## 25. Information preservation

Current builders map:

- XIRR vs BM -> PERF-V01,
- active alpha -> V02,
- alpha gauge -> V03,
- asset vs FX -> V04,
- segment alpha -> V05/V06,
- gainers/losers -> V07,
- ISIN history -> V08,
- FX impact -> V04/V09,
- P&L decomposition -> V04/V09.

## 26. Interaction

Segment selection filters performance table.

Instrument selection opens instrument history.

Benchmark/alpha visuals drill to Evidence for raw benchmark observations when available.

## 27. Performance

Portfolio performance history queried once per active period/window.

Segment marts may be batched by requested dimension.

Instrument history lazy.

## 28. Tests

- XIRR null,
- benchmark null,
- active delta,
- period-close/latest,
- asset + FX P&L relationship where source defines it,
- segment sorting,
- local/base labels,
- instrument-history lazy query.

## 29. Responsive layout

Wide desktop:
- portfolio-vs-benchmark and active-alpha views form the primary paired row,
- P&L decomposition and segment ranking may pair,
- instrument performance table spans full width.

Standard laptop:
- multi-series trends retain full legend and axis labels,
- bubble/ranking views stack when point labels would collide.

Narrow layout:
- all analytical visuals stack,
- trend charts use taller mobile-safe heights,
- segment tables scroll horizontally,
- no benchmark, alpha, FX or period-close context is removed.

## 30. Acceptance criteria

- [ ] performance KPI set implemented;
- [ ] portfolio-vs-benchmark trend implemented;
- [ ] alpha trend implemented;
- [ ] compact alpha indicator implemented;
- [ ] asset-vs-FX decomposition implemented;
- [ ] segment alpha ranking implemented;
- [ ] segment bubble context implemented;
- [ ] gainers/losers implemented;
- [ ] instrument history implemented;
- [ ] currency performance implemented;
- [ ] benchmark null semantics preserved;
- [ ] period-close/latest distinction preserved;
- [ ] no return methodology duplicated;
- [ ] current performance analytics preserved;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 31. Completion evidence

Provide:

- performance source/metric matrix,
- benchmark semantics matrix,
- old/new visual map,
- period-close/latest screenshots,
- null tests,
- query-count report.

## 32. Non-goals

Do not calculate a new return engine.

PFETL Core remains authoritative for returns and benchmark methodology.
