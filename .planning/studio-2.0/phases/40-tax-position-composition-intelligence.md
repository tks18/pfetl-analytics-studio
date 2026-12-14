# Phase 40 - Tax Position & Composition Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-3.5 focused engineering days (FED)**
Batch: **5 - Specialist workbenches**
Depends on: **Phase 39**
Primary analytical question: **What is the consolidated FY tax position, what drives it, and how complete is the estimate?**
Primary sources: **gold.tax_financial_year_summary, gold.tax_income_breakdown, silver.ref_financial_year_parameters**

## 1. Objective

Redesign Tax Position into a consolidated FY cockpit covering:

- ledger income
- investment gain/loss
- estimated ledger and investment tax
- credits
- total indicative liability
- net payable
- unrealized exposure
- harvesting savings context
- effective-rate context
- income-head/subhead/source composition
- readiness/completeness
- historical FY movement

## 2. Section order

~~~text
1. FY / run / rules context
2. Tax Position Hero KPIs
3. Tax Liability Bridge
4. Income Head Composition
5. Source / Subhead Composition
6. Multi-FY Position Trend
7. Effective Rate & Exposure Context
8. Estimate Completeness / Readiness
9. FY Parameters / Methodology
~~~

## 3. KPI TAX-01: Total Ledger Income

- Source: FY summary
- Aggregation: selected FY authoritative value
- Format: currency
- Comparison: prior available FY
- Tooltip: current, prior, delta, event count when available

## 4. KPI TAX-02: Investment Gain/Loss

- Source: FY summary
- Format: currency
- Preserve negative losses
- Comparison: prior FY

## 5. KPI TAX-03: Estimated Ledger Tax

- Format: currency
- Completeness badge: complete / partial / unavailable
- Tooltip includes estimate count and missing count

## 6. KPI TAX-04: Estimated Investment Tax

Same completeness semantics as TAX-03.

This is consolidated Core output, not lot-level recalculation.

## 7. KPI TAX-05: Total Indicative Tax Liability

Use the authoritative summary field when present.

Any legacy compatibility fallback must be removed once the authoritative Core field is available.

Completeness badge is mandatory.

## 8. KPI TAX-06: Tax Credits

- Format: currency
- Preserve Core sign convention
- Tooltip explains payable effect

## 9. KPI TAX-07: Indicative Net Tax Payable

- Source: authoritative summary field
- Format: currency
- Completeness mandatory
- Do not reconstruct using a different sign convention

## 10. KPI TAX-08: Unrealized Tax Liability

- Authoritative indicative exposure
- Format: currency
- Drill: Investment Tax Context

## 11. KPI TAX-09: Harvestable Tax Savings

- Authoritative consolidated estimate
- Format: currency
- Preserve null/completeness
- Drill: Investment Tax Context

## 12. KPI TAX-10: Effective Indicative Tax Rate

Use a Core direct field when available.

Otherwise a transparent display derivation may use known liability divided by eligible positive income base only when:

- denominator definition is explicit
- estimate completeness is shown
- zero/negative denominator yields unavailable

This is not presented as a statutory filing rate.

## 13. KPI TAX-11: Event Readiness

Display:

- Ready count
- Check Required count
- Total event count

Prefer compact ratio plus counts.

## 14. KPI TAX-12: Estimate Coverage

Use covered estimate count / eligible estimate count only if the denominator is well-defined.

Otherwise show explicit counts rather than a misleading percentage.

## 15. Visual TAX-V01: Tax Liability Waterfall

Question:

What components produce the consolidated indicative payable?

Use a reconciliation waterfall with:

1. Estimated Ledger Tax
2. Estimated Investment Tax
3. Other authoritative liability component if present
4. Tax Credits
5. Indicative Net Tax Payable

Unrealized exposure remains outside the current-payable bridge.

The waterfall must mathematically reconcile under Core sign conventions.

## 16. Visual TAX-V02: Income Head Composition

Ranked horizontal bars by Income Head.

Value:

- event amount

Tooltip:

- event amount
- estimated tax
- event count
- readiness/completeness

## 17. Visual TAX-V03: Head -> Subhead -> Source Flow

Use Sankey only for non-negative flow values.

Hierarchy:

~~~text
Income Head
  -> Tax Subhead
  -> Source Type
~~~

Negative/loss events are not inserted as negative Sankey links.

They must be represented separately or with an explicitly documented absolute-flow treatment.

## 18. Visual TAX-V04: Source-Type Composition

Ranked bars by source type.

Show:

- event amount
- estimated tax in tooltip
- readiness/completeness

## 19. Visual TAX-V05: Multi-FY Liability Trend

Across FY:

- total indicative liability
- net payable
- credits

Use one common currency axis.

Missing FY values remain gaps/unavailable, not zero.

## 20. Visual TAX-V06: Multi-FY Economic Base

Grouped/diverging bars:

- ledger income
- investment gain/loss

Negative investment losses remain below zero.

## 21. Visual TAX-V07: Effective Rate by Head

Scatter/quadrant using only valid rows.

x:

- event/income amount

y:

- known estimated tax / known amount or authoritative effective rate

bubble:

- event count

Incomplete or zero-denominator rows are excluded or shown unavailable.

## 22. Visual TAX-V08: Estimate Completeness Matrix

Rows/sections:

- Ledger
- Investment
- Total
- Event readiness

Values include:

- complete count
- missing count
- Ready
- Check Required

Prefer matrix/stacked bars over decorative gauges.

## 23. Visual TAX-V09: Current Liability vs Unrealized Context

Grouped bars:

- current indicative liability
- unrealized tax exposure
- harvestable tax savings

Do not stack them into one total.

They represent different economic concepts.

## 24. Income breakdown table

Columns:

- FY
- income head
- tax subhead
- source type
- event amount
- estimated tax
- estimate count
- missing count
- Ready count
- Check Required count
- completeness

## 25. FY parameter panel

Group run-pinned parameters into:

- FY dates/cutoffs
- equity
- gold
- debt MF
- other/default
- ordinary-income estimate
- macro assumptions

Read-only methodology/provenance only.

## 26. Information preservation

Current mappings:

- FY trend -> TAX-V05/V06
- composition donut -> V02/V04
- indicative exposure -> V09
- head breakdown -> V02
- source type -> V04
- readiness/completeness -> V08
- waterfall -> V01
- multi-FY liability -> V05
- breakdown YoY -> V05/V06/table
- effective rate -> V07
- head/rate quadrant -> V07
- head Sankey -> V03

No current position/composition question is lost.

## 27. Null/completeness rules

For every tax amount:

- zero means source says zero
- null means unavailable
- known partial total is labeled partial
- completeness badge is visible for incomplete estimates

Partial totals must not look identical to complete totals.

## 28. Interaction

- Income head selection filters the breakdown table.
- Tax subhead selection filters breakdown/reconciliation context.
- Unrealized/harvest KPI navigates to Investment Tax Context.
- FY trend click changes FY only through typed FY-selection action.

## 29. Responsive layout

Wide:

- hierarchical KPI groups
- V01 full width
- V02/V04 paired
- V03 full width or 2:1 with V08
- V05/V06 paired
- V07/V09 paired

Narrow:

- all visuals stack
- Sankey and matrix become taller
- parameter groups collapse independently
- table scrolls horizontally
- no completeness information is removed

## 30. Performance

One Tax Position snapshot serves:

- KPI values
- current-FY breakdown
- all-FY trend
- parameters

No one-query-per-visual design.

## 31. Tests

Cover:

- complete/partial/all-missing estimates
- positive and negative investment gain
- credits
- waterfall reconciliation
- effective-rate denominator
- Sankey negative-flow handling
- current/prior FY
- missing FY observations
- historical parameter provenance

## 32. Acceptance criteria

- [ ] Tax Position KPI hierarchy implemented
- [ ] liability waterfall reconciles
- [ ] head composition implemented
- [ ] head/subhead/source flow implemented safely
- [ ] source composition implemented
- [ ] multi-FY trends implemented
- [ ] effective-rate context uses valid data only
- [ ] completeness matrix implemented
- [ ] liability vs unrealized context implemented
- [ ] income breakdown table implemented
- [ ] historical parameters visible
- [ ] partial estimates remain visibly partial
- [ ] current analytical questions preserved
- [ ] query budget passes
- [ ] visual regression passes
- [ ] full quality gate passes

## 33. Completion evidence

Provide:

- KPI/source matrix
- waterfall equation
- completeness behavior matrix
- old/new visual map
- wide/narrow screenshots
- historical-rules fixture
- query-count report

## 34. Non-goals

Do not calculate statutory return liability.

This workspace consolidates and explains PFETL Core tax outputs.
