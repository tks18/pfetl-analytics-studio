# Phase 23 - Household Income Intelligence

Status: **Implementation specification**
Estimated implementation effort: **M | 2-3 focused engineering days (FED)**
Batch: **3 - Overview and Household**
Depends on: **Phase 22**
Primary analytical question: **How resilient, diversified and sustainable is household income?**
Primary sources: **gold.cashflow_income_breakdown, gold.cashflow_efficiency_analytics, gold.core_monthly_fact, relevant Silver transaction drills**

## 1. Objective

Redesign the Income tab into a complete income-resilience workspace.

The tab must go beyond "how much did I earn?" and explain:

- where income came from,
- how stable it is,
- how dependent it is on active work,
- how much is passive,
- how taxable it is,
- how concentrated it is,
- which accounts/channels receive it,
- which transactions support the totals.

## 2. Section order

~~~text
1. Income State KPIs
2. Income Trend & Stability
3. Active vs Passive Resilience
4. Source / Category Composition
5. Taxability Composition
6. Account / Receipt Mix
7. Income Concentration & Dependency
8. Transaction Drill
9. Methodology / Source
~~~

## 3. KPI INC-01: Total Income

- ID: `household_income_total`
- Source: authoritative selected-period income total
- Aggregation: SUM
- Format: currency
- Comparison: equivalent comparison period
- Positive direction: contextual
- Tooltip:
  - total,
  - prior/comparison total,
  - delta amount,
  - delta percent,
  - number of contributing income records if available
- Drill: Income transaction list

## 4. KPI INC-02: Active Income

- Source: income classification in Gold breakdown
- Aggregation: SUM
- Format: currency
- Tooltip:
  - amount,
  - share of total,
  - comparison share
- Drill: active income transactions

## 5. KPI INC-03: Passive Income

- Aggregation: SUM
- Format: currency
- Tooltip:
  - amount,
  - share,
  - passive coverage contribution
- Drill: passive income transactions

## 6. KPI INC-04: Passive Income Share

- Calculation: passive / total income using authoritative components
- Format: percent
- Null: unavailable when denominator zero
- Positive direction: higher generally improves diversification, but label as composition rather than advice

## 7. KPI INC-05: Active Dependency

- Source: authoritative cashflow efficiency metric where available
- Format: percent
- Positive direction: lower dependency
- Tooltip:
  - active income,
  - total income,
  - metric definition

## 8. KPI INC-06: Passive Coverage of Core Expense

- Source: `gold.cashflow_efficiency_analytics`
- Format: percent/ratio according to semantic definition
- Tooltip:
  - passive income,
  - core expense,
  - coverage
- Drill: Cashflow/Expense

## 9. KPI INC-07: Taxable Income Share

- Source: income breakdown taxability classification
- Format: percent
- Tooltip:
  - taxable amount,
  - non-taxable amount,
  - unknown/unclassified amount if any
- Null: do not fold unknown into non-taxable

## 10. KPI INC-08: Income Concentration

Use the strongest available concentration signal from source-level income composition.

Preferred:

- HHI/effective-source count if the domain already calculates or can derive safely from selected-period source shares.

If deriving in Studio:

- formula must be a presentation analytical metric documented in semantic layer,
- source shares must sum correctly,
- do not label it a Core financial truth.

Display:

- HHI or effective source count,
- top-source share.

## 11. Visual INC-V01: Monthly Income Trend

Analytical question:

> Is income growing, stable or volatile?

Chart type:

- monthly line or bars for total income,
- trailing 3M average line.

Source:

- Gold monthly income/core mart.

Tooltip:

- month,
- total,
- 3M average,
- comparison-year equivalent if available.

No zero fill for missing months unless calendar semantics explicitly require it.

## 12. Visual INC-V02: Cash vs Non-Cash Income

Chart type:

- stacked monthly bars.

Encoding:

- x: month,
- y: amount,
- stack: cash / non-cash.

Tooltip:

- each amount,
- share,
- total.

Purpose:

- preserve current cash/non-cash analytical question.

## 13. Visual INC-V03: Active vs Passive Trend

Chart type:

- stacked area or stacked bars by month.

Tooltip:

- active,
- passive,
- passive share.

Use consistent active/passive colors.

## 14. Visual INC-V04: Income Source Ranking

Chart type:

- ranked horizontal bar.

Source:

- income source/category dimension.

Sort:

- descending selected-period amount.

Show:

- top 10 or readable threshold,
- remaining grouped as Other.

Tooltip:

- amount,
- share,
- active/passive,
- taxable flag where consistent.

Click:

- filters transaction drill to source.

## 15. Visual INC-V05: Income Hierarchy

Chart type:

- sunburst.

Hierarchy:

- Active/Passive
  -> Income Category
  -> Income Source

Use only dimensions actually populated.

Value:

- amount.

Tooltip:

- node amount,
- share of parent,
- share of total.

This preserves and improves current hierarchy analysis.

## 16. Visual INC-V06: Taxability Composition

Chart type:

- 100% stacked bar or compact composition bar.

Buckets:

- taxable,
- non-taxable,
- unknown/unclassified.

Do not use donut if three-way percentage bar reads more precisely.

Tooltip:

- amount and share.

## 17. Visual INC-V07: Account / Receipt Mix

Chart type:

- ranked bar by receiving account/account type.

Purpose:

> Which accounts receive household income?

Tooltip:

- account/account type,
- amount,
- share,
- transaction count where available.

Do not display sensitive raw account identifiers beyond existing masking conventions.

## 18. Visual INC-V08: Income Resilience Quadrant

Analytical question:

> Which income sources are large but unstable versus stable but smaller?

Only implement if monthly source history is available at sufficient grain.

Chart type:

- quadrant scatter.

x:

- income stability/volatility metric.

y:

- selected-period or trailing income amount/share.

Bubble/label:

- source.

Reference lines:

- median or explicitly documented threshold.

If history grain does not support a defensible stability metric, replace this visual with a concentration Pareto rather than fabricate volatility.

## 19. Visual INC-V09: Income Pareto

Fallback or complementary visual.

Chart type:

- descending bars + cumulative share line.

Purpose:

> How many sources generate 80% of income?

This is appropriate for concentration.

## 20. Stability metric

If Studio derives volatility:

- use monthly income observations for each source over a declared minimum history,
- do not compute CV when mean is zero,
- mark insufficient history,
- document formula.

This metric belongs in semantic/analytics contracts before visualization.

## 21. Transaction drill

Income transactions table should support:

- date,
- amount,
- category,
- source,
- active/passive,
- taxability,
- destination account,
- evidence/source references where available.

Clicking composition visuals applies local typed filters to this table.

## 22. Filters

Global filters:

- period,
- existing semantic household filters.

Income-local filters are:

- active/passive,
- taxability,
- source/category.

Local filters do not mutate other Household tabs unless explicitly promoted.

## 23. Tooltip standard

Every income chart should expose exact currency values, not only percentages.

Where shares appear, show both amount and share.

## 24. Null/completeness

Unknown taxability remains Unknown.

Unknown account mapping remains Unclassified.

Missing monthly source history remains Insufficient History.

Do not coerce unknown categories into Other unless the source is genuinely categorized as Other.

## 25. Information preservation

Current Income visuals/questions must map to:

- trend -> INC-V01,
- cash/non-cash -> INC-V02,
- active/passive -> INC-V03,
- composition -> INC-V04/V05,
- taxability -> INC-V06,
- account mix -> INC-V07,
- existing gauge/coverage -> KPI INC-06 / compact target visual if still useful.

No meaningful current income visual is silently removed.

## 26. Responsive layout

Wide:

- KPI strip,
- V01/V03 paired,
- V04/V06 paired,
- V05 full or 2:1 with V07,
- resilience/Pareto,
- table.

Narrow:

- stacked,
- hierarchy chart taller,
- table horizontal scroll.

## 27. Performance

Income tab should use one coherent snapshot plus bounded transaction drill.

Do not query separately for each chart.

## 28. Tests

- total income reconciliation,
- active + passive = classified income within tolerance,
- taxable composition preserves unknown,
- source shares sum to ~100% for classified total,
- Pareto cumulative non-decreasing,
- null/empty history,
- local drill filter mapping.

## 29. Acceptance criteria

- [ ] income KPI set implemented;
- [ ] monthly trend implemented;
- [ ] cash/non-cash implemented;
- [ ] active/passive implemented;
- [ ] source ranking implemented;
- [ ] hierarchy implemented;
- [ ] taxability implemented;
- [ ] account mix implemented;
- [ ] resilience quadrant or documented Pareto fallback implemented;
- [ ] transaction drill linked;
- [ ] unknown classifications preserved;
- [ ] current income analytics preserved;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 30. Completion evidence

Provide:

- KPI matrix,
- visual matrix,
- reconciliation tests,
- old/new preservation map,
- wide/narrow screenshots,
- query-count report.

## 31. Non-goals

Do not perform tax liability calculations here.

Income taxability is classification/context. Tax liability remains in Tax/Core.
