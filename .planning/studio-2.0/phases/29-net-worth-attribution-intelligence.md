# Phase 29 - Net Worth & Attribution Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-3.5 focused engineering days (FED)**
Batch: **4 - Wealth and Investments**
Depends on: **Phase 28**
Primary analytical question: **How is net worth changing, and how much change comes from savings, markets, FX and residual attribution?**
Primary sources: **gold.core_monthly_fact, gold.wealth_asset_breakdown**

## 1. Objective

Redesign the first half of Wealth around net-worth state, growth and attribution.

This phase must make the difference between:

- book wealth,
- market wealth,
- savings-driven growth,
- market-driven growth,
- FX effects,
- real/inflation-adjusted growth,
- unexplained/residual attribution

explicit and inspectable.

## 2. Section order

~~~text
1. Net-Worth State KPIs
2. Market vs Book Wealth Trend
3. Period Attribution Bridge
4. Monthly Attribution Trend
5. Nominal vs Real Wealth Growth
6. Asset-Group Contribution
7. Attribution Quality / Residual Diagnostics
8. Drill to Asset Detail
~~~

## 3. KPI WLT-NW-01: Market Net Worth

- Source: `gold.core_monthly_fact.Total_Net_Worth_Market`
- Aggregation: LATEST
- Format: currency
- Comparison: comparison-period close or prior observation
- Tooltip:
  - market NW,
  - book NW,
  - unrealized cushion,
  - as-of date.

## 4. KPI WLT-NW-02: Book Net Worth

- Source: `Total_Net_Worth_Book` or exact authoritative field.
- LATEST.
- Currency.
- Comparison same semantics as market NW.

## 5. KPI WLT-NW-03: Unrealized Cushion

- Formula/source: authoritative closing unrealized P&L or Market NW - Book NW only when semantically equivalent.
- Currency.
- Positive/negative context.
- Tooltip states whether sourced directly or derived.

## 6. KPI WLT-NW-04: Period Net-Worth Change

- Closing market NW - opening market NW.
- Currency.
- Must reconcile to attribution components.

## 7. KPI WLT-NW-05: Savings Contribution

- Sum of `Net_Savings_Flow` over selected period.
- Currency.
- Share of total change only when total change non-zero.

## 8. KPI WLT-NW-06: Market Return Contribution

- Sum of `Market_Return_Flow`.
- Currency.

## 9. KPI WLT-NW-07: Attribution Residual

- Sum of `Attribution_Residual`.
- Currency.
- Tone:
  - neutral when immaterial,
  - attention when large relative to change.
- Threshold must be explicit and display-oriented, not a claim of accounting error.

## 10. KPI WLT-NW-08: YoY Market NW Growth

- Source: authoritative Core field.
- Percent.
- LATEST.

## 11. KPI WLT-NW-09: Real YoY NW Growth

- Source: authoritative real growth field.
- Percent.
- Studio must not recreate inflation adjustment.

## 12. Visual WLT-V01: Market vs Book Net-Worth Trend

Chart type:

- two-line trend.

x:

- month-end.

y:

- market NW,
- book NW.

Optional area:

- market-book difference if legible.

Tooltip:

- month,
- market NW,
- book NW,
- difference,
- unrealized P&L.

## 13. Visual WLT-V02: Period Attribution Waterfall

Steps:

1. Opening Market Assets/Net Worth basis used by authoritative attribution
2. Net Savings
3. Market Return
4. Attribution Residual
5. Closing Market Assets/Net Worth

Use the exact Core relationship represented in the source fields. Do not mix asset delta and liability-adjusted NW if those are not mathematically identical.

The title/methodology must state the base being reconciled.

## 14. Visual WLT-V03: Monthly Attribution Contributions

Chart type:

- relative stacked bars by month:
  - Net Savings,
  - Market Return,
  - Residual.

Optional line:

- monthly Asset Market Delta.

Purpose:

> Which driver dominated each month?

## 15. Visual WLT-V04: Cumulative Wealth-Origin Contribution

Chart type:

- stacked area or cumulative lines showing cumulative:
  - savings contribution,
  - market contribution,
  - residual.

Purpose:

> Over the selected window, what has accumulated as the source of wealth growth?

Cumulative construction is a Studio analytical presentation derived from authoritative monthly flows and must be documented.

## 16. Visual WLT-V05: Nominal vs Real NW Growth

Chart type:

- line:
  - YoY nominal NW growth,
  - YoY real NW growth.

Tooltip:

- nominal,
- real,
- inflation gap.

If real growth unavailable, show explicit unavailable state rather than replacing with nominal.

## 17. Visual WLT-V06: Asset-Group Market Delta Contribution

Source:

- asset breakdown/history if authoritative group-level delta exists.

Chart type:

- ranked diverging bars.

Purpose:

> Which asset groups contributed most to wealth change?

If group-level change cannot be reliably derived from current/previous comparable asset snapshots, do not fake attribution. Use market-value change labeled clearly as change, not contribution.

## 18. Visual WLT-V07: Attribution Residual Trend

Chart type:

- monthly bars around zero.

Reference:

- zero.

Tooltip:

- residual,
- total asset market delta,
- residual share where denominator meaningful.

Purpose:

> Is unexplained attribution persistently material?

## 19. Attribution diagnostic rules

Do not call residual "error" automatically.

Use labels:

- residual,
- unexplained/other attribution,
- reconciliation residual.

Only show warning when an explicitly documented materiality threshold is exceeded.

## 20. Drill behaviour

- Savings contribution -> Household Cashflow
- Market return -> Investments Performance
- Asset group contribution -> Wealth asset detail
- Residual -> asset breakdown/attribution detail

Carry selected period.

## 21. Partial-period semantics

Market/book stock values use as-of observation.

Flows use selected overlap period.

If the selected date window is partial within a monthly bucket, show partial-period badge and avoid misleading prior-period percentage comparisons where current semantics suppress them.

## 22. Information preservation

Current Wealth visuals for:

- NW trend,
- attribution bridge,
- attribution trend,
- market/book difference,
- nominal/real growth

must map directly to WLT-V01 through WLT-V07.

## 23. Responsive layout

Wide:

- KPIs,
- V01 full/hero,
- V02/V03 paired,
- V04/V05 paired,
- V06/V07 paired.

Narrow:

- stack all,
- waterfall and diverging bars tall enough for labels.

## 24. Tests

- opening + savings + market + residual reconciliation,
- market/book null handling,
- partial period,
- nominal/real source fidelity,
- cumulative contribution monotonic arithmetic,
- negative market return,
- negative total change,
- residual materiality.

## 25. Acceptance criteria

- [ ] state KPI set implemented;
- [ ] market/book trend implemented;
- [ ] period attribution waterfall implemented;
- [ ] monthly attribution implemented;
- [ ] cumulative wealth-origin view implemented;
- [ ] nominal/real growth implemented;
- [ ] asset-group contribution implemented only with defensible data;
- [ ] residual diagnostic implemented;
- [ ] cross-drills implemented;
- [ ] no inflation methodology duplicated;
- [ ] attribution invariant passes;
- [ ] current NW/attribution analytics preserved;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 26. Completion evidence

Provide:

- KPI/visual matrix,
- attribution equation and tolerance,
- source-field mapping,
- old/new preservation map,
- screenshots,
- invariant tests.

## 27. Non-goals

Do not optimize asset allocation here.

This phase explains wealth state and origin.
