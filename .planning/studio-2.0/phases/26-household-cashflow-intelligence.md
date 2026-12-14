# Phase 26 - Household Cashflow Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-3.5 focused engineering days (FED)**
Batch: **3 - Overview and Household**
Depends on: **Phase 25**
Primary analytical question: **How did cash move through the household, what was retained or deployed, and does it reconcile?**
Primary sources: **gold.cashflow_activity_summary, gold.cashflow_efficiency_analytics, gold.core_monthly_fact, Silver transfer/transaction drill sources**

## 1. Objective

Redesign Cashflow into a complete movement, retention, deployment and reconciliation workspace.

This tab is about **actual flows**, not budget targets.

It must explain:

- opening and closing cash position,
- operating inflow/outflow,
- investing/deployment activity,
- financing/transfer activity where available,
- retained cash,
- investment deployment,
- internal transfers,
- reconciliation difference,
- liquidity/runway context.

## 2. Section order

~~~text
1. Cashflow State KPIs
2. Monthly Cash Generation Trend
3. Operating / Investing / Financing Activity
4. Cashflow Statement Waterfall
5. Household Money-Flow Sankey
6. Savings / Deployment Efficiency
7. Transfer & Reconciliation Diagnostics
8. Liquidity / Runway Context
9. Transaction/Transfer Drill
10. Methodology
~~~

## 3. KPI CF-01: Total Income

Contextual value from cashflow statement.

Format: currency.

Do not duplicate full Income tab analysis.

## 4. KPI CF-02: Total Expense

Contextual cashflow outflow.

Format: currency.

## 5. KPI CF-03: Net Cashflow

- authoritative selected-period net cashflow,
- format currency,
- comparison equivalent prior period,
- positive direction: positive.

## 6. KPI CF-04: Savings Rate

- source: cashflow efficiency / authoritative Core field,
- format percent,
- comparison: prior period.

## 7. KPI CF-05: Retained Cash / Savings Flow

Use authoritative retained/savings component.

Distinguish from net cashflow if they are not semantically identical.

Tooltip must explain the distinction.

## 8. KPI CF-06: Capital Deployed

- investment/deployment outflow,
- format currency,
- comparison period.

## 9. KPI CF-07: Deployment Rate

If authoritative or safely derived:

~~~text
capital deployed / positive savings or investable flow
~~~

Only implement if denominator semantics are stable and documented.

Otherwise omit.

## 10. KPI CF-08: Liquidity Runway

- authoritative months metric,
- point-in-time,
- not additive.

## 11. KPI CF-09: Internal Transfers

- sum of internal transfer value for selected period,
- format currency,
- drill to transfers.

Internal transfers must not inflate income or expense.

## 12. KPI CF-10: Unreconciled Difference

- source: `gold.cashflow_activity_summary`,
- format currency,
- ideal target: zero,
- tone:
  - neutral/success at zero within tolerance,
  - warning outside tolerance.

The tolerance must use existing Core/reconciliation semantics or a documented display tolerance.

## 13. Visual CF-V01: Monthly Income / Expense / Net Cashflow

Chart type:

- grouped or stacked monthly bars for income/expense,
- net cashflow line/bar overlay.

Purpose:

> How consistently is the household generating surplus cash?

Tooltip:

- income,
- expense,
- net,
- savings rate.

## 14. Visual CF-V02: Activity Statement

Analytical question:

> How much cash movement came from operating, investing and financing activities?

Chart type:

- grouped bars by activity over time or current-period activity bars.

Source:

- `gold.cashflow_activity_summary`.

Required activity labels:

- Operating,
- Investing,
- Financing,

only where supported by Core classifications.

Internal transfers should be separately identified if Core treats them outside these totals.

## 15. Visual CF-V03: Cashflow Statement Waterfall

Chart type:

- waterfall.

Required steps based on available authoritative fields:

1. Opening Cash Balance
2. Operating Cashflow
3. Investing Cashflow
4. Financing Cashflow
5. Internal Transfer Net effect if not already excluded/zero
6. Unreconciled Difference if needed
7. Closing Cash Balance

The bridge must reconcile to closing cash.

If opening/closing balances are unavailable, use:

~~~text
Income
- Expense
- Deployment
± Other Activity
= Net Cashflow
~~~

but label it "Cashflow Composition", not a balance bridge.

## 16. Visual CF-V04: Household Money-Flow Sankey

Analytical question:

> Where did money enter, move and leave the household?

Possible structure:

~~~text
Income sources
  ↓
Cash pool
  ├─ Core expense
  ├─ Non-core expense
  ├─ Investment deployment
  ├─ Transfers
  └─ Retained cash
~~~

Use authoritative flow categories.

Internal transfers must not appear as external consumption.

Tooltip:

- flow amount,
- share of inflow,
- activity classification.

## 17. Visual CF-V05: Savings and Deployment Efficiency

Chart type:

- monthly paired lines/bars:
  - savings rate,
  - deployment rate/value.

Purpose:

> Is retained cash being converted into invested capital?

If deployment rate is unavailable, pair:

- net savings amount,
- deployed amount.

## 18. Visual CF-V06: Cashflow Activity Trend

Chart type:

- stacked bars by O/I/F activity per month.

This preserves activity analysis beyond current-period totals.

## 19. Visual CF-V07: Transfer Flow

If internal transfer source/destination data is available:

- Sankey or chord-like flow is not required; use Sankey only if accounts form meaningful flow network.

Nodes:

- source account/account type,
- destination account/account type.

Value:

- transfer amount.

Mask sensitive account identity according to existing conventions.

If only totals exist, use ranked source/destination bars.

## 20. Visual CF-V08: Reconciliation Trend

Chart type:

- line/bar of unreconciled difference over time.

Reference line:

- zero.

Purpose:

> Is cashflow reconciliation consistently clean?

Tooltip:

- month,
- difference,
- activity totals,
- reconciliation status if available.

## 21. Visual CF-V09: Liquidity Runway Trend

Chart type:

- line in months.

Source:

- authoritative efficiency/wealth metric.

Reference:

- no invented target unless configured/defined.

May show historical median for context if useful.

## 22. Cashflow statement table

Provide a compact tabular statement:

Rows:

- opening balance,
- operating inflow/outflow,
- investing,
- financing,
- internal transfers,
- reconciliation adjustment/difference,
- closing balance.

Columns:

- current period,
- comparison period,
- delta.

Use only available authoritative fields.

## 23. Transfer semantics

Internal transfers:

- never counted as income,
- never counted as expense,
- displayed separately,
- included in cash movement reconciliation only according to Core semantics.

## 24. Reconciliation semantics

Do not "fix" unreconciled differences in Studio.

Display the authoritative difference.

Drill should help locate contributing transactions/activities.

## 25. Drill behaviour

- income component -> Income transactions,
- expense component -> Expense transactions,
- deployment -> Investments / relevant transactions,
- transfer -> Transfer transaction list,
- unreconciled difference -> transaction/activity diagnostic drill.

## 26. Filters

Cashflow-local filters are:

- activity,
- account,
- transaction kind.

Do not filter a balance bridge in a way that makes opening/closing balances inconsistent without explicit warning.

## 27. Partial-period behaviour

Cashflow flows may be partial.

Point-in-time balances remain as-of dates.

Clearly distinguish flow period vs stock date.

## 28. Information preservation

Map current:

- cashflow trend,
- savings/deployment,
- waterfall,
- activity summary,
- Sankey,
- runway,
- transfers,
- reconciliation health,

to CF-V01 through CF-V09 / statement table.

No current flow question lost.

## 29. Responsive layout

Wide:

- KPIs,
- V01/V02 paired,
- V03 full,
- V04 full or wide,
- V05/V09 paired,
- V06/V08 paired,
- V07 transfer flow,
- statement table.

Narrow:

- stack,
- Sankey taller,
- statement horizontal scroll.

## 30. Performance

High-level cashflow snapshot should use Gold marts.

Transaction-level transfer/reconciliation drill lazy-loads.

Do not build page-level summaries from full Silver transaction tables.

## 31. Tests

- net cashflow reconciliation,
- O/I/F totals,
- transfer exclusion from income/expense,
- waterfall reconciliation,
- unreconciled difference zero/non-zero,
- partial period,
- null liquidity,
- drill mapping.

## 32. Acceptance criteria

- [ ] cashflow KPI set implemented;
- [ ] monthly net cashflow trend implemented;
- [ ] O/I/F activity implemented;
- [ ] statement waterfall reconciles;
- [ ] money-flow Sankey implemented;
- [ ] savings/deployment efficiency implemented;
- [ ] transfer analysis implemented;
- [ ] reconciliation trend implemented;
- [ ] liquidity context implemented;
- [ ] cashflow statement table implemented;
- [ ] internal transfers not double counted;
- [ ] unreconciled difference remains truthful;
- [ ] current Cashflow analytics preserved;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 33. Completion evidence

Provide:

- cashflow data-contract matrix,
- waterfall reconciliation proof,
- transfer-accounting tests,
- old/new preservation matrix,
- screenshots,
- query-count report.

## 34. Non-goals

Do not recreate accounting/reconciliation methodology in Studio.

Cashflow explains Core results; Core remains authoritative.
