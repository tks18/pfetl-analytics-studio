# Phase 24 - Household Expense Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-3.5 focused engineering days (FED)**
Batch: **3 - Overview and Household**
Depends on: **Phase 23**
Primary analytical question: **Where is household spending going, how essential is it, and what behaviour is changing?**
Primary sources: **gold.cashflow_expense_breakdown, gold.cashflow_efficiency_analytics, gold.core_monthly_fact, relevant Silver transaction drills**

## 1. Objective

Redesign the Expense tab into a spending-behaviour and lifestyle-intelligence workspace.

The tab must answer:

- how much was spent,
- how spending changed,
- how much is core vs discretionary/non-core,
- which categories dominate,
- how inflation changes the picture,
- how spending varies over time,
- which transactions drive unusual movement.

## 2. Section order

~~~text
1. Expense State KPIs
2. Monthly Spend & Real Spend Trend
3. Core vs Non-Core Behaviour
4. Category Composition
5. Spending Concentration / Pareto
6. Temporal Spending Pattern
7. Cash / Non-Cash and Account Mix
8. Budget Context
9. Transaction Drill
10. Methodology
~~~

## 3. KPI EXP-01: Total Expense

- ID: `household_expense_total`
- Source: selected-period authoritative expense
- Aggregation: SUM
- Format: currency
- Comparison: equivalent prior period
- Positive direction: lower generally favorable but context-sensitive
- Tooltip:
  - total,
  - prior total,
  - delta,
  - core/non-core split
- Drill: expense transactions

## 4. KPI EXP-02: Core Expense

- Source: core classification
- Format: currency
- Tooltip:
  - amount,
  - share of expense,
  - comparison.

## 5. KPI EXP-03: Non-Core Expense

- Source: non-core classification
- Format: currency
- Tooltip:
  - amount,
  - share,
  - comparison.

## 6. KPI EXP-04: Non-Core Share

- Formula: non-core / classified expense
- Format: percent
- Null when denominator zero.

Do not label as "bad spending"; present as discretionary/lifestyle share.

## 7. KPI EXP-05: Real / Inflation-Adjusted Expense

- Source: authoritative inflation-adjusted expense value from Core mart where available
- Format: currency
- Tooltip:
  - nominal,
  - real,
  - inflation basis/period if exposed.

Studio must not independently recreate inflation methodology.

## 8. KPI EXP-06: Expense Growth

- Comparison: selected period vs comparison period
- Prefer total expense delta percent.
- If partial-period comparison is not equivalent, clearly flag or suppress misleading growth.

## 9. KPI EXP-07: Top Category Share

- Source: category composition
- Format: percent
- Tooltip:
  - top category,
  - amount,
  - share.

## 10. KPI EXP-08: Spending Concentration

- HHI/effective-category count if derived from selected-period shares.
- Must be semantic/presentation metric, documented.
- Use only classified categories.

## 11. Visual EXP-V01: Nominal vs Real Expense Trend

Analytical question:

> Is spending growth genuine behaviour or partly inflation?

Chart type:

- monthly nominal expense line/bar,
- real/inflation-adjusted line.

Tooltip:

- nominal,
- real,
- gap,
- month.

Do not compute inflation locally.

## 12. Visual EXP-V02: Core vs Non-Core Trend

Chart type:

- stacked monthly bars.

Tooltip:

- core,
- non-core,
- each share,
- total.

Interaction:

- click stack -> local filter/drill.

## 13. Visual EXP-V03: Category Ranking

Chart type:

- horizontal ranked bars.

Sort:

- descending amount.

Top-N:

- show up to a readable threshold, group remainder as Other if needed.

Tooltip:

- amount,
- share,
- core/non-core,
- transaction count where available.

## 14. Visual EXP-V04: Expense Hierarchy Treemap

Hierarchy:

- Core/Non-Core
  -> Category
  -> Subcategory where available.

Value:

- amount.

Tooltip:

- amount,
- parent share,
- total share.

Treemap is preferred over sunburst here because category comparison benefits from area.

## 15. Visual EXP-V05: Expense Pareto

Chart type:

- descending category bars,
- cumulative share line.

Purpose:

> Which few categories account for most spending?

Provide 80% reference line.

Tooltip:

- category amount,
- category share,
- cumulative share.

## 16. Visual EXP-V06: Spending Calendar / Temporal Heatmap

Only if daily transaction grain is available.

Preferred:

- calendar heatmap or day-of-week x week/month heatmap.

Purpose:

> When does spending cluster?

Value:

- daily expense.

Tooltip:

- date,
- amount,
- transaction count,
- largest category if available without extra query.

If daily grain is insufficient, use monthly category heatmap instead.

## 17. Visual EXP-V07: Category-by-Month Heatmap

Useful even when calendar view exists.

x:

- month.

y:

- top expense categories.

value:

- amount or share.

Purpose:

> Which categories are driving specific months?

## 18. Visual EXP-V08: Cash vs Non-Cash Expense

Chart type:

- 100% or absolute stacked bars depending current semantic usefulness.

Show both amount and share in tooltip.

## 19. Visual EXP-V09: Account / Payment Mix

Ranked bar by source/payment account or account type.

Apply masking rules.

Purpose:

> Which accounts/channels are funding expenses?

## 20. Visual EXP-V10: Budget Variance Context

Compact chart or comparison strip:

- actual expense,
- budget target,
- variance.

Budget owns the authoritative target semantics.

This visual is contextual and drills to Budget.

## 21. Transaction drill

Expense table fields should include:

- date,
- amount,
- category,
- subcategory,
- core/non-core,
- cash/non-cash,
- source account,
- merchant/description where available and safe,
- evidence/source reference.

Visual selections filter this table locally.

## 22. Outlier/exception logic

If an "unusual spending" diagnostic is added:

- use explicit documented rule,
- e.g. category amount > trailing average by threshold or statistical rule,
- require sufficient history,
- label as unusual relative to history, not as financially bad.

Do not add black-box anomaly scoring in this phase.

## 23. Budget integration

Expense page may show target/variance context but must not duplicate Budget service logic.

## 24. Information preservation

Map current:

- core/non-core,
- real expense,
- cash split,
- treemap,
- heatmap,
- category composition,
- budget comparison,

to the new visuals above.

No current analytical question lost.

## 25. Null semantics

- unknown category stays Unclassified,
- unknown core/non-core stays Unknown if source permits,
- missing real expense stays unavailable,
- no spending is zero only when authoritative source has a real zero.

## 26. Responsive layout

Wide:

- KPIs,
- V01/V02 paired,
- V03/V05 paired,
- V04 full width,
- V06/V07 paired if both used,
- V08/V09 paired,
- V10 + transaction drill.

Narrow:

- stack all,
- heatmap horizontally scrollable or taller,
- table scroll.

## 27. Performance

One expense snapshot should support V01-V10 except bounded transaction drill.

Daily heatmap may use a separate lazy query if its grain is significantly larger.

## 28. Tests

- total expense reconciliation,
- core + non-core + unknown = classified total,
- nominal/real null behaviour,
- category shares sum correctly,
- Pareto cumulative monotonic,
- heatmap date/category mapping,
- drill filtering.

## 29. Acceptance criteria

- [ ] expense KPI set implemented;
- [ ] nominal vs real trend implemented;
- [ ] core/non-core trend implemented;
- [ ] category ranking implemented;
- [ ] hierarchy treemap implemented;
- [ ] Pareto implemented;
- [ ] temporal heatmap implemented with justified grain;
- [ ] cash/non-cash implemented;
- [ ] account mix implemented;
- [ ] budget context implemented;
- [ ] transaction drill linked;
- [ ] current expense analytics preserved;
- [ ] unknown/null semantics preserved;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 30. Completion evidence

Provide:

- KPI/visual matrices,
- preservation map,
- reconciliation tests,
- heatmap-grain decision,
- screenshots,
- query-count report.

## 31. Non-goals

Do not create behavioural spending advice or budgeting recommendations.

This phase explains spending; Budget owns targets and planning.
