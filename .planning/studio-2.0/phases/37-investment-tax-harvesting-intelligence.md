# Phase 37 - Investment Tax & Harvesting Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-4 focused engineering days (FED)**
Batch: **4 - Wealth and Investments**
Depends on: **Phase 36**
Primary analytical question: **Where does current portfolio tax exposure sit, and which authoritative harvest/maturity opportunities deserve inspection?**
Primary sources: **authoritative lot tax fields, investment Gold marts, Core tax classification outputs**
Must preserve: **Core tax methodology; Studio remains indicative and read-only**

## 1. Objective

Create a dedicated investment-tax and harvesting intelligence layer without turning Studio into a tax engine or trading recommender.

The workspace must organize authoritative Core outputs around:

- tax if sold,
- LTCG/STCG exposure,
- harvestable tax savings,
- loss harvesting candidates,
- maturity timing,
- tax completeness,
- priority/context.

## 2. Ownership boundary

Core owns:

- tax classification,
- holding type,
- statutory rates,
- estimated tax,
- harvest flags/recommendation fields,
- LTCG maturity date.

Studio owns:

- ranking,
- grouping,
- visualization,
- drill,
- comparison,
- completeness communication.

Studio must not invent tax rates or eligibility rules.

## 3. Section order

~~~text
1. Investment-Tax KPIs
2. Tax If Sold Exposure
3. Harvestable Gains / Losses
4. Harvest Priority Context
5. LTCG Maturity Timing
6. Tax Exposure by Segment
7. Completeness / Missing Estimate Diagnostics
8. Lot Drill
9. Methodology / Disclaimer
~~~

## 4. KPI TAXINV-01: Total Tax If Sold

- Sum authoritative estimated tax for included lots/holdings.
- Currency.
- Display completeness badge and missing count.
- Never silently coalesce missing estimates to zero.

## 5. KPI TAXINV-02: Unrealized Gain Subject to Tax

- Aggregate positive unrealized gains for tax-relevant open positions.
- Currency.
- Classification according to Core.

## 6. KPI TAXINV-03: Harvestable Loss

- Aggregate authoritative harvestable loss amount if provided.
- If Core exposes candidate flag but not aggregate field, aggregate candidate losses transparently.

## 7. KPI TAXINV-04: Indicative Harvestable Tax Savings

- Sum authoritative estimated savings.
- Currency.
- Null/incomplete preserved.

## 8. KPI TAXINV-05: LTCG-Eligible Value

- Market value currently eligible LTCG.

## 9. KPI TAXINV-06: Near-Maturity STCG Value

Presentation bucket:

- market value of STCG lots maturing within 30 days.

The 30-day window is explicitly a UI timing bucket, not a tax rule.

## 10. KPI TAXINV-07: Tax Estimate Completeness

Show:

- complete/incomplete,
- missing lot count,
- covered market value % if computable.

## 11. Visual TAXINV-V01: Tax If Sold by Holding

Chart type:

- ranked horizontal bars.

x:

- estimated tax.

Color:

- LTCG/STCG or tax type.

Tooltip:

- instrument,
- lot/holding,
- unrealized gain,
- estimated tax,
- tax type,
- completeness,
- days to LTCG.

## 12. Visual TAXINV-V02: Pre-Tax Gain vs Estimated Tax

Chart type:

- grouped bars:
  - unrealized gain,
  - estimated tax.

Top holdings/lots by absolute exposure.

Purpose:

> How much of pre-tax gain is potentially consumed by tax?

Do not show an implied effective tax rate when estimated tax is incomplete.

## 13. Visual TAXINV-V03: Harvest Recommendation Distribution

Use authoritative harvest recommendation/category field.

Chart type:

- ranked bars or composition.

Categories exactly as Core emits.

Do not rename categories into stronger recommendation language.

## 14. Visual TAXINV-V04: Harvest Priority Quadrant

Retain current analytical question.

Preferred axes, subject to current authoritative fields:

x:

- tax savings / loss magnitude.

y:

- days to LTCG or alpha/return context.

Bubble:

- market value.

Quadrant labels must be descriptive, not "Sell Now".

Examples:

- High Savings / Near Maturity,
- High Savings / Distant Maturity,
- Low Savings / Near Maturity,
- Low Savings / Distant Maturity.

## 15. Visual TAXINV-V05: LTCG Maturity Ladder

Reuse Phase 36 maturity contract with tax context.

Tooltip adds:

- tax if sold now,
- tax if sold after current Core maturity classification if such future estimate is actually available.

Do not simulate future tax if Core does not provide it.

## 16. Visual TAXINV-V06: Tax Exposure by Asset Class

Stacked bars by class:

- LTCG estimated tax,
- STCG estimated tax,
- other tax types if present.

Tooltip:

- gain,
- estimated tax,
- market value,
- completeness.

## 17. Visual TAXINV-V07: Tax Exposure by Currency / Country

Only if tax fields and allocation dimensions can be joined without changing grain incorrectly.

Prefer one dimension selector rather than multiple duplicate charts.

## 18. Visual TAXINV-V08: Completeness Matrix

Rows:

- asset class / tax type / source.

Columns:

- covered lots,
- missing estimates,
- covered market value,
- missing market value.

Purpose:

> Can the tax exposure be trusted as complete?

## 19. Candidate table

Columns:

- instrument,
- lot ID,
- market value,
- unrealized gain/loss,
- holding type,
- days to LTCG,
- tax if sold,
- estimated savings,
- harvest category,
- completeness.

Sort options:

- tax savings,
- loss magnitude,
- maturity,
- market value.

## 20. Harvest terminology

The UI must use language such as:

- "candidate",
- "indicative",
- "tax context",
- "harvestable savings estimate".

Avoid:

- "recommended trade",
- "sell",
- "execute".

Unless Core field is literally named recommendation, even then display the canonical category with methodology disclosure rather than imperative language.

## 21. Completeness propagation

If any included lot lacks required estimate:

- total tax if sold may still show known total only if explicitly labeled "Known estimated tax",
- a completeness badge must accompany it,
- missing count and uncovered value must be shown.

Do not present partial total as complete total.

## 22. FY context

Where applicable show current FY under the selected tax rules/provenance.

Tax phase remains run-pinned.

Historical run viewing must use historical FinancialRules provenance already supplied by Studio context.

## 23. Drill

All visuals drill to Phase 36 lot table/detail with typed filters.

Tax workspace does not duplicate lot detail implementation.

## 24. Information preservation

Current builders map:

- tax harvest figure -> TAXINV-V03,
- harvest priority quadrant -> V04,
- tax-if-sold -> V01/V02,
- LTCG maturity ladder/gauge -> V05 + KPI,
- pre/after-tax -> Phase 36 + V02,
- holding-type tax split -> V06.

## 25. Testing

- complete tax estimates,
- partial estimates,
- all missing,
- LTCG/STCG,
- harvest category,
- near maturity,
- zero gain,
- losses,
- historical rules context,
- lot drill.

## 26. Disclaimer/methodology

Display compact methodology:

- indicative,
- based on PFETL Core tax rules/output,
- not statutory filing advice,
- run/rules provenance.

Do not overuse disclaimer copy on every card; place it at workspace/section level.

## 27. Performance and query orchestration

The tax/harvest workspace reuses Phase-36 lot summary data wherever possible.

Allowed additional queries:
- authoritative tax-completeness aggregation when not present in the lot snapshot,
- selected candidate/lot detail on demand.

Do not:
- query tax-if-sold separately per chart,
- recalculate tax rates in Studio,
- load full historical lot evidence for the initial tab.

A query-count test must prove that KPI totals, tax ranking, harvest distribution and completeness views reuse shared typed data.

## 28. Responsive layout

Wide desktop:
- tax-if-sold and harvest-priority views may pair,
- maturity and segment exposure sections use balanced two-column rows,
- candidate table spans full width.

Standard laptop:
- priority quadrant receives sufficient width for labels,
- completeness matrix stacks when needed.

Narrow layout:
- all visuals stack,
- maturity ladder/priority quadrant use taller heights,
- candidate table scrolls horizontally,
- methodology/disclaimer remains visible,
- no completeness warning is hidden.

## 29. Acceptance criteria

- [ ] investment-tax KPI set implemented;
- [ ] tax-if-sold ranking implemented;
- [ ] pre-tax vs tax implemented;
- [ ] harvest distribution implemented;
- [ ] priority quadrant implemented;
- [ ] maturity context implemented;
- [ ] segment tax exposure implemented;
- [ ] completeness matrix implemented;
- [ ] candidate table implemented;
- [ ] completeness propagated;
- [ ] historical rules provenance respected;
- [ ] no tax methodology duplicated;
- [ ] no imperative trading recommendation language;
- [ ] current tax/harvest analytics preserved;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 30. Completion evidence

Provide:

- tax field/source matrix,
- completeness behavior matrix,
- terminology review,
- old/new preservation map,
- historical-rules test,
- screenshots.

## 31. Non-goals

Do not estimate alternative future statutory tax scenarios unless Core already provides them.

This phase organizes authoritative tax context, not tax planning simulation.
