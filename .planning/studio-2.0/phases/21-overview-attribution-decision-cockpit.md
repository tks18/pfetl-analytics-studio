# Phase 21 - Overview Attribution & Decision Cockpit

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-3.5 focused engineering days (FED)**
Batch: **3 - Overview and Household**
Depends on: **Phase 20**
Change type: **analytical + visualization + interaction enrichment**
Primary question: **Why did my financial position change, and what deserves attention?**

## 1. Objective

Complete the Overview redesign by turning the lower half of the page into a decision cockpit that explains drivers, composition, flow, risk and provenance.

This phase owns:

- attribution,
- money flow,
- trend synthesis,
- composition,
- decision diagnostics,
- cross-workspace drills.

It must preserve current analytical breadth while making relationships clearer.

## 2. Final Overview section order

After Phase 21:

~~~text
1. Workspace / period / run context
2. Financial state hero KPIs
3. Household / portfolio / risk compact KPI groups
4. Period Net-Worth Attribution
5. Personal Money Flow
6. Wealth & Liquidity Composition
7. Portfolio Performance & Allocation Context
8. Household Income/Expense Composition
9. FIRE Progress & Trajectory
10. Decision Diagnostics
11. Data Health / Provenance
~~~

This is the authoritative default order.

## 3. Visual OVR-V01: Net-Worth Attribution Bridge

Analytical question:

> What transformed opening market net worth into closing market net worth?

Chart type:

- waterfall / bridge using Phase 14 attribution primitive.

Source:

- `gold.core_monthly_fact`.

Required steps:

1. Opening Market Net Worth
2. Net Savings Flow
3. Market Return Flow
4. Attribution Residual
5. Closing Market Net Worth

Optional contextual values:

- Closing Book Net Worth
- Unrealized Cushion

Encoding:

- x: attribution step
- y: currency amount
- positive/negative semantic coloring
- opening/closing as totals
- residual neutral/warning if materially large

Tooltip:

- exact amount,
- share of total NW change where mathematically valid,
- source field,
- period.

Interaction:

- click Net Savings -> Household Cashflow
- click Market Return -> Investments Performance
- click Residual -> Wealth attribution detail

Null:

- if required components unavailable, render explicit unavailable state, not partial misleading waterfall.

## 4. Visual OVR-V02: Net-Worth Attribution Trend

Analytical question:

> Over recent months, how much of wealth growth came from savings vs markets?

Chart type:

- combination trend:
  - market NW line,
  - book NW line,
  - stacked or grouped monthly contribution bars for net savings and market return.

Source:

- `gold.core_monthly_fact`.

Window:

- existing chart-window logic, with clear label.

Tooltip:

- month,
- market NW,
- book NW,
- savings flow,
- market return flow,
- residual,
- unrealized cushion.

Drill:

- Wealth.

## 5. Visual OVR-V03: Personal Money Flow Sankey

Analytical question:

> Where did period income come from and where did it go?

Chart type:

- Sankey using Phase 14 flow primitive.

Source:

- `gold.cashflow_income_breakdown`,
- `gold.cashflow_expense_breakdown`,
- authoritative retained/deployed values.

Required structure:

~~~text
Income sources
   ↓
Total inflow pool
   ├─ Core expenses
   ├─ Non-core expenses
   ├─ Other outflows
   └─ Retained / deployed capital
~~~

Do not limit source categories merely because the current inline implementation uses a top-5 approximation unless required for readability.

If many categories exist:

- aggregate minor categories into Other using a documented threshold/top-N rule.

Tooltip:

- source/target,
- amount,
- share of total inflow,
- category contribution.

Interaction:

- income node -> Household Income filtered to category
- expense node -> Household Expense filtered to bucket
- retained/deployed -> Household Cashflow / Investments

## 6. Visual OVR-V04: Cashflow Efficiency Trend

Analytical question:

> Is household cash generation and savings efficiency improving?

Chart type:

- grouped/stacked monthly bars for income and expense,
- net cashflow overlay,
- optional savings-rate secondary line only if legibility remains high.

Source:

- core monthly fact / cashflow efficiency mart.

Tooltip:

- income,
- expense,
- net cashflow,
- savings rate,
- deployment amount.

Interaction:

- month click -> Household selected month.

## 7. Visual OVR-V05: Wealth Market vs Book Composition

Analytical question:

> Which asset groups make up net worth, and how much is market uplift vs book basis?

Chart type:

- grouped horizontal bar by asset group:
  - market balance,
  - book balance.

Source:

- `gold.wealth_asset_breakdown`.

Sort:

- descending market absolute value.

Color:

- market = primary actual,
- book = comparison/base.

Tooltip:

- group,
- market,
- book,
- difference,
- liquid/illiquid,
- currency exposure where available.

Interaction:

- click group -> Wealth filtered/drilled.

## 8. Visual OVR-V06: Liquidity & Wealth Mix

Analytical question:

> How much wealth is liquid, illiquid and liability-constrained?

Chart type:

- 100% stacked bar or compact composition visual.

Required buckets:

- liquid assets,
- illiquid assets,
- liabilities/debt where authoritative values permit.

Source:

- wealth asset breakdown.

Use a sunburst only if hierarchy adds information beyond the existing Wealth page. Overview should remain concise.

## 9. Visual OVR-V07: Portfolio Return Context

Analytical question:

> Is the investment portfolio outperforming its benchmark, and how has that evolved?

Chart type:

- line:
  - portfolio XIRR,
  - benchmark XIRR,
  - optional active-return shaded delta or separate compact strip.

Source:

- investment portfolio history.

Tooltip:

- as-of date,
- portfolio XIRR,
- benchmark,
- active return,
- portfolio market value.

Interaction:

- drill to Investments Performance.

## 10. Visual OVR-V08: Asset-Class Allocation Context

Analytical question:

> Where is invested capital concentrated today?

Chart type:

- ranked horizontal bar, not donut by default.

Source:

- `gold.investment_by_class`.

Encoding:

- y: asset class
- x: market weight %
- optional marker/reference for target if future target data exists.

Sort:

- descending weight.

Tooltip:

- market value,
- weight,
- XIRR if available,
- unrealized P&L if available.

Interaction:

- drill to Investments Allocation filtered by class.

## 11. Visual OVR-V09: Income Composition

Analytical question:

> What are the largest current income sources?

Chart type:

- ranked horizontal bar or lollipop.

Source:

- `gold.cashflow_income_breakdown`.

Sort:

- descending amount.

Tooltip:

- source/category,
- amount,
- share,
- active/passive classification,
- taxability where available.

Interaction:

- Household Income.

## 12. Visual OVR-V10: Expense Composition

Analytical question:

> Which categories and lifestyle buckets are driving expenses?

Chart type:

- ranked horizontal bar with semantic bucket color or stacked bar by core/non-core.

Source:

- `gold.cashflow_expense_breakdown`.

Tooltip:

- category,
- amount,
- share,
- core/non-core,
- real/inflation-adjusted value if authoritative and relevant.

Interaction:

- Household Expense.

## 13. Visual OVR-V11: FIRE Progress

Analytical question:

> How close am I to FI and is progress accelerating?

Use two linked elements:

1. compact bullet/gauge for current FI coverage vs 100%;
2. trajectory line for FI coverage / target corpus over time.

Source:

- `gold.wealth_fire_analytics`.

Tooltip:

- FI coverage,
- target corpus,
- Lean FI,
- Coast FI where available,
- Monte Carlo success probability.

Interaction:

- FIRE workspace.

## 14. Decision diagnostics section

This section must contain compact, non-duplicative decision signals.

Candidate signals using authoritative metrics:

- savings rate deterioration,
- expense acceleration,
- concentration warning,
- benchmark underperformance,
- tax estimate incomplete,
- liquidity runway below threshold,
- active-income dependency high,
- foreign exposure concentration,
- FI probability decline,
- attribution residual unusually large.

Rules:

- no invented financial advice,
- no deterministic "good/bad" thresholds unless existing Core/semantic rules define them,
- threshold-based signals must state the threshold source,
- otherwise phrase as comparison/attention signal.

## 15. Diagnostics representation

Use:

- insight strip/cards,
- severity icon/tone,
- concise explanation,
- linked drill.

Do not create another wall of KPIs.

## 16. Cross-filter behaviour

Overview should use minimal cross-filtering.

Allowed:

- chart click -> filtered drill/navigation.

Avoid:

- one Overview chart silently filtering the entire page, because the page is a broad cockpit and linked filtering could confuse context.

## 17. Tooltip standard

Every visual must include:

- exact value,
- period/date,
- comparison/share where useful,
- source/methodology through panel disclosure.

Do not repeat title text in tooltip.

## 18. Information preservation

Required mapping from current visual to new visual:

| Current | New |
|---|---|
| Attribution bridge | OVR-V01 improved |
| NW attribution trend | OVR-V02 improved |
| Money-flow Sankey | OVR-V03 improved |
| Cashflow efficiency | OVR-V04 improved |
| Wealth split | OVR-V05 improved |
| Liquid/illiquid KPI/visual | OVR-V06 |
| Portfolio return | OVR-V07 improved |
| Asset-class mix | OVR-V08 improved |
| Income breakup | OVR-V09 |
| Expense breakup | OVR-V10 |
| FI gauge + trajectory | OVR-V11 |

Existing deployment-flow information must be preserved either:

- inside OVR-V03 Sankey,
- OVR-V04 tooltip/series,
- or a compact dedicated deployment diagnostic if neither fully preserves it.

The implementation must prove this explicitly.

## 19. Responsive layout

### Wide

- V01 full width or 2:1 with diagnostics
- V03 Sankey + V11 FIRE side by side where legible
- V02/V04 paired
- V05/V06 paired
- V07/V08 paired
- V09/V10 paired

### Narrow

- all stacked,
- charts retain minimum readable height,
- Sankey may use taller layout,
- no visual removed.

## 20. Loading sequence

1. state KPIs,
2. V01 attribution,
3. V03/V11 decision visuals,
4. trend sections,
5. composition sections,
6. diagnostics,
7. provenance.

Reuse shared snapshot query groups.

## 21. Performance budget

Overview must not execute one query per visual.

Expected query families should remain bounded around:

- core monthly,
- cashflow efficiency/breakups,
- wealth breakdown,
- portfolio,
- tax,
- FIRE,
- health/provenance.

Query-count test must assert no visual-level N+1 pattern.

## 22. Analytical tests

For each visual, fixtures must cover:

- normal positive/negative values,
- null values,
- comparison,
- filtered period,
- empty source.

Attribution invariant:

~~~text
Opening NW
+ Net Savings
+ Market Return
+ Residual
≈ Closing NW
~~~

within authoritative Core tolerance.

## 23. Visual regression

Capture:

- wide Overview,
- narrow Overview,
- selected/partial-period state,
- tax-incomplete state,
- empty/locked state.

## 24. Acceptance criteria

- [ ] attribution bridge implemented;
- [ ] attribution trend implemented;
- [ ] money-flow Sankey improved;
- [ ] cashflow efficiency trend implemented;
- [ ] wealth market/book composition implemented;
- [ ] liquidity composition implemented;
- [ ] portfolio return context implemented;
- [ ] asset-class allocation context implemented;
- [ ] income composition implemented;
- [ ] expense composition implemented;
- [ ] FIRE progress/trajectory implemented;
- [ ] decision diagnostics implemented;
- [ ] all current meaningful Overview analytics preserved;
- [ ] cross-drills implemented;
- [ ] null/completeness semantics preserved;
- [ ] no page-wide confusing cross-filter;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 25. Completion evidence

Provide:

- final section map,
- visual specification matrix,
- old-to-new information-preservation matrix,
- wide/narrow screenshots,
- query-count report,
- analytical invariant test report,
- visual-regression report.

## 26. Non-goals

Overview does not become a substitute for domain workspaces.

It summarizes and explains. Detailed evidence remains in Household, Wealth, Investments, Tax and FIRE.
