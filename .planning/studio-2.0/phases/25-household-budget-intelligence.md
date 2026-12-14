# Phase 25 - Household Budget Intelligence

Status: **Implementation specification**
Estimated implementation effort: **M | 2-3 focused engineering days (FED)**
Batch: **3 - Overview and Household**
Depends on: **Phase 24**
Primary analytical question: **Am I operating within my household plan, and where are the largest target deviations?**
Primary sources: **gold.forecast_budget_variance, gold.cashflow_efficiency_analytics, authoritative supporting Gold marts**

## 1. Objective

Redesign the Budget tab into a target-versus-actual control workspace.

The tab must explain:

- what the household planned,
- what actually happened,
- which categories/buckets deviated,
- whether income and expense targets are being met,
- how much savings/deployment remains,
- which variances deserve attention,
- whether the selected period is complete enough to judge fairly.

This phase owns target/variance semantics. Expense and Cashflow may display context, but must not independently recreate budget calculations.

## 2. Section order

~~~text
1. Budget State KPIs
2. Actual vs Target Summary
3. Budget Variance Bridge
4. Category / Bucket Variance
5. Savings & Deployment Target Progress
6. Runway / Remaining Budget
7. Variance Trend
8. Budget Health / Completeness
9. Drill to Transactions
10. Methodology
~~~

## 3. KPI BUD-01: Budgeted Income

- Source: `gold.forecast_budget_variance`
- Format: currency
- Aggregation: authoritative selected-period target semantics
- Comparison: prior target only if meaningful
- Null: unavailable if no target configured.

## 4. KPI BUD-02: Actual Income

- Source: same Gold budget/actual mart or authoritative income total
- Format: currency
- Comparison:
  - against budget target,
  - optionally prior period in tooltip.
- Favorable direction: actual >= target generally favorable.

## 5. KPI BUD-03: Income Variance

- Formula: actual income - budgeted income using authoritative components
- Format: currency
- Secondary percent variance where target non-zero
- Positive direction: positive.

## 6. KPI BUD-04: Budgeted Expense

- Source: authoritative target
- Format: currency.

## 7. KPI BUD-05: Actual Expense

- Source: actual expense from budget mart / authoritative household expense
- Format: currency
- Comparison: against budget.

## 8. KPI BUD-06: Expense Variance

Define displayed sign clearly.

Preferred:

~~~text
Budget Variance = Budget - Actual
~~~

so positive means underspend / budget remaining.

If current Core mart defines the opposite sign, preserve Core semantics and label explicitly.

Do not invert values silently.

## 9. KPI BUD-07: Savings Target Achievement

- Source: budget/efficiency mart
- Format: percent
- Formula: actual savings / savings target where target > 0
- Target: 100%
- Null: unavailable if target absent/zero.

## 10. KPI BUD-08: Deployment Target Achievement

- Source: actual investment/deployment vs target if the budget mart provides the target
- Format: percent
- Target: 100%
- If no authoritative deployment target exists, do not fabricate one. Retain actual deployment only.

## 11. KPI BUD-09: Remaining Expense Budget

- Formula: budgeted expense - actual expense for selected valid period
- Format: currency
- Negative value indicates overspend.
- Tooltip:
  - target,
  - actual,
  - remaining,
  - period completion.

## 12. KPI BUD-10: Budget Health

A compact status model, not a synthetic score unless Core already provides one.

Possible states:

- On Track,
- Watch,
- Overspent,
- Target Missing,
- Partial Period,
- Incomplete.

Rules must be explicit and based on authoritative variance/completeness fields.

Avoid opaque composite scores.

## 13. Visual BUD-V01: Actual vs Budget Overview

Chart type:

- grouped bars.

Buckets:

- Income,
- Expense,
- Savings,
- Investment/Deployment if target exists.

Encoding:

- target vs actual.

Tooltip:

- target,
- actual,
- absolute variance,
- percentage variance.

## 14. Visual BUD-V02: Budget Variance Waterfall

Analytical question:

> Which budget components explain the net over/under-performance?

Chart type:

- waterfall using reconciliation primitive.

Potential steps:

1. Planned Net Savings
2. Income Variance
3. Expense Variance
4. Investment/Deployment Variance if semantically relevant
5. Actual Net Savings

Only include steps supported by the authoritative mart.

Do not construct a mathematically invalid bridge.

## 15. Visual BUD-V03: Category Budget Variance Ranking

If category-level targets exist:

- horizontal diverging bar.

x:

- variance amount.

y:

- category.

Color:

- favorable/unfavorable semantic.

Sort:

- absolute variance descending.

If category-level targets do not exist, do not fabricate category budgets. Use bucket-level variance instead.

## 16. Visual BUD-V04: Budget Utilization

Chart type:

- bullet/progress bars per budget bucket/category.

Show:

- actual,
- target,
- utilization percent,
- remaining/overspend.

Use gauge only for a small number of high-level targets; repeated bullets are more readable.

## 17. Visual BUD-V05: Savings / Deployment Progress

Chart type:

- paired bullet/progress visuals.

Savings:

- actual retained savings vs target.

Deployment:

- actual invested/deployed vs target only if target exists.

Tooltip:

- amount,
- target,
- achievement percent,
- remaining.

## 18. Visual BUD-V06: Remaining Budget / Runway

Analytical question:

> At the current pace, how much budget headroom remains?

Use only if the mart supports elapsed-period context and meaningful remaining budget.

Preferred:

- bullet or remaining-balance chart,
- not a speculative forecast unless Core provides forecast logic.

If actual daily burn/run-rate is derived in Studio:

- formula documented,
- clearly labeled projection,
- require sufficient elapsed period.

## 19. Visual BUD-V07: Variance Trend

Chart type:

- monthly line/bar of:
  - income variance,
  - expense variance,
  - net savings variance.

Source:

- monthly budget variance mart.

Tooltip:

- target,
- actual,
- variance for each measure.

## 20. Visual BUD-V08: Budget Activity Sankey

Preserve current budget/cash movement Sankey only if it communicates actual-vs-target meaning.

Preferred structure:

~~~text
Budgeted Income
     ↓
Actual Income
     ↓
Expense / Savings / Deployment outcomes
~~~

If this duplicates Cashflow's actual money Sankey without target context, retire it and preserve the information through BUD-V01/V02 instead.

The preservation matrix must make this decision explicit.

## 21. Budget completeness

The tab must surface:

- missing target,
- partial-period selection,
- unavailable actual,
- unsupported category target.

A missing target is not zero.

## 22. Partial period policy

When selected period is incomplete:

- show partial-period badge,
- actual vs full-period target must be labeled carefully,
- where a prorated target exists authoritatively, use it,
- otherwise do not imply overspend/underspend as final.

## 23. Drill behaviour

Budget variance selection drills to:

- Expense transactions for expense variance,
- Income transactions for income variance,
- Cashflow/Investments for savings/deployment variance.

Carry:

- selected period,
- relevant category/bucket filter.

## 24. Budget-to-Expense boundary

Expense may show budget context.

Budget owns:

- target,
- variance,
- utilization,
- remaining budget.

Expense owns:

- observed spending behaviour.

No duplicated budget query logic.

## 25. Budget-to-Cashflow boundary

Cashflow owns actual movement and reconciliation.

Budget owns plan-vs-actual.

A cashflow waterfall and budget-variance waterfall may both exist because they answer different questions.

## 26. Information preservation

Map current Budget visuals:

- target vs actual -> BUD-V01,
- variance waterfall -> BUD-V02,
- target gauges/progress -> BUD-V04/V05,
- runway -> BUD-V06 if valid,
- trend/activity -> BUD-V07,
- health -> KPI BUD-10,
- Sankey -> BUD-V08 or explicitly superseded.

No current analytical question is removed without replacement.

## 27. Responsive layout

Wide:

- KPI groups,
- V01/V04 paired,
- V02 full width,
- V03/V05 paired,
- V06/V07 paired,
- health/drill.

Narrow:

- stack,
- diverging category chart gets taller,
- progress bars full width.

## 28. Performance

Budget snapshot should support all high-level visuals.

Category drill may lazy-load.

Do not query targets independently for every KPI.

## 29. Tests

- target/actual equality,
- positive/negative variance,
- zero target,
- missing target,
- partial period,
- savings achievement,
- utilization,
- category variance,
- drill mapping.

Bridge invariant if BUD-V02 exists must reconcile mathematically.

## 30. Acceptance criteria

- [ ] budget KPI set implemented;
- [ ] actual-vs-target overview implemented;
- [ ] variance waterfall implemented where mathematically valid;
- [ ] category/bucket variance implemented;
- [ ] utilization/progress implemented;
- [ ] savings target progress implemented;
- [ ] deployment target only shown if authoritative;
- [ ] runway uses defensible semantics;
- [ ] variance trend implemented;
- [ ] budget health explicit;
- [ ] partial-period handling truthful;
- [ ] missing target != zero;
- [ ] current Budget analytics preserved/superseded explicitly;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 31. Completion evidence

Provide:

- target/actual data-contract matrix,
- variance sign convention,
- old/new visual preservation matrix,
- partial-period screenshots,
- bridge reconciliation tests,
- query-count report.

## 32. Non-goals

Do not introduce automated budgeting recommendations or optimization algorithms.

This phase explains performance against configured targets.
