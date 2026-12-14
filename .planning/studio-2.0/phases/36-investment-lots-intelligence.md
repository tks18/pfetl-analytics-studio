# Phase 36 - Investment Lots Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 3-4.5 focused engineering days (FED)**
Batch: **4 - Wealth and Investments**
Depends on: **Phase 35**
Primary analytical question: **Which open lots drive current tax/maturity exposure, and how do holding period, alpha and after-tax economics differ across lots?**
Primary sources: **authoritative PFETL lot-level Gold/Silver outputs exposed by current investment lot queries**
Must preserve: **FIFO/lot truth from Core; Studio must not recalculate lot depletion**

## 1. Objective

Redesign the Lots workspace into a lot-level maturity, performance and tax-context analyzer.

The page must explain:

- current lot inventory,
- STCG/LTCG mix,
- days to LTCG,
- unrealized gain/loss,
- current market value,
- pre-tax vs after-tax economics,
- lot alpha/benchmark context,
- maturity ladder,
- harvest candidate context,
- underlying lot detail.

Core remains authoritative for lot identity, quantity, cost basis, holding type, tax classification and depletion.

## 2. Existing baseline

Current lot analytics already include builders for:

- holding-type split,
- harvest recommendation,
- days-to-LTCG,
- lot alpha scatter,
- pre-vs-after-tax,
- gain/loss by class,
- LTCG maturity ladder,
- tax-if-sold,
- harvest-priority quadrant,
- LTCG gauge.

Existing models include:

- `LotFilter`,
- `LotSummaryRow`,
- `LotKpiSummary`,
- `LotPageSnapshot`,
- `LotDetailSection`,
- `LotDetailSnapshot`.

All useful analytical questions must be retained.

## 3. Section order

~~~text
1. Lot State KPIs
2. Holding-Type / Maturity Composition
3. LTCG Maturity Ladder
4. Lot Gain/Loss
5. Lot Alpha / Benchmark Context
6. Pre-Tax vs After-Tax Economics
7. Harvest Context
8. Lot Table
9. Lot Detail
10. Methodology / Provenance
~~~

## 4. KPI LOT-01: Open Lot Count

- Count of current eligible open lots.
- Integer.
- Respect active lot filters.

## 5. KPI LOT-02: Open Market Value

- Sum current market value across matching open lots.
- Currency.

## 6. KPI LOT-03: Unrealized Gain/Loss

- Authoritative lot unrealized gain/loss aggregated.
- Currency.
- Optional percentage only if denominator/cost basis valid.

## 7. KPI LOT-04: LTCG-Eligible Market Value

- Market value of lots currently classified LTCG.
- Currency.
- Tooltip includes share of open lot value.

## 8. KPI LOT-05: STCG Market Value

- Market value of STCG lots.
- Currency.

## 9. KPI LOT-06: Next LTCG Maturity

- Minimum positive days to LTCG among eligible STCG lots.
- Format: days/date.
- Label selected instrument/lot where useful.
- Null if no future maturity.

## 10. KPI LOT-07: Tax If Sold

- Sum authoritative lot tax-if-sold estimate.
- Currency.
- Null/incomplete preserved.
- Must display tax-estimate completeness.

## 11. KPI LOT-08: Harvestable Tax Savings

- Sum authoritative harvestable savings where available.
- Currency.
- Not a recommendation to transact.

## 12. KPI LOT-09: Average / Weighted Lot Alpha

Use only if a defensible weighting exists.

Preferred:

- market-value weighted alpha over valid lots.

If current model does not support a coherent aggregate, omit and show median/top/bottom instead.

## 13. Visual LOT-V01: Holding-Type Split

Chart type:

- 100% stacked bar or two-part composition.

Buckets:

- LTCG,
- STCG,
- other/unknown where source classification permits.

Values:

- market value, not merely lot count.

Tooltip:

- market value,
- lot count,
- share.

This improves the current holding-type split.

## 14. Visual LOT-V02: LTCG Maturity Ladder

Chart type:

- maturity ladder / horizontal timeline.

x:

- LTCG eligibility date or days-to-LTCG.

y:

- lot/instrument.

Size/annotation:

- market value.

Group:

- instrument/class.

Rules:

- only STCG lots with a future LTCG date,
- sort nearest maturity first,
- allow top-N or scroll for readability.

Tooltip:

- lot ID,
- instrument,
- acquisition date,
- eligibility date,
- days remaining,
- market value,
- unrealized gain/loss,
- tax-if-sold.

## 15. Visual LOT-V03: Days-to-LTCG Distribution

Chart type:

- histogram or ranked bars.

Purpose:

> How much of the STCG book is nearing long-term maturity?

Weight:

- market value if supported by histogram weighting,
- otherwise show count with companion value summary.

Do not mix count and value without labeling.

## 16. Visual LOT-V04: Lot Gain/Loss by Asset Class

Chart type:

- diverging bars by class.

Value:

- aggregate unrealized gain/loss.

Tooltip:

- gain/loss,
- market value,
- lot count.

## 17. Visual LOT-V05: Lot Alpha Scatter

x:

- lot age / holding days or benchmark return context, depending authoritative current model.

y:

- lot alpha / active return.

Bubble:

- market value.

Color:

- holding type or gain/loss sign.

The implementation must inspect current LotSummary fields and select the current authoritative axes. Do not create an axis from missing data.

## 18. Visual LOT-V06: Pre-Tax vs After-Tax Outcome

Chart type:

- paired horizontal bars per top lot/instrument:
  - pre-tax unrealized gain,
  - after-tax gain if sold.

Where after-tax value is not directly provided, derive only as:

~~~text
pre-tax gain - authoritative estimated tax
~~~

and label as indicative.

Null estimated tax -> after-tax unavailable, not equal to pre-tax.

## 19. Visual LOT-V07: Tax If Sold Ranking

Chart type:

- ranked bars by lot/instrument.

x:

- authoritative estimated tax if sold.

Tooltip:

- gain/loss,
- holding type,
- tax type/rate where available,
- completeness,
- days to LTCG.

## 20. Visual LOT-V08: Maturity Value Buckets

Buckets:

- already LTCG,
- <=30 days,
- 31-90,
- 91-180,
- >180 days.

Value:

- market value.

This gives a compact maturity distribution.

Threshold bucket definitions are presentation categories and must be documented.

## 21. Lot filters

Required typed filters:

- instrument / ISIN,
- class/type/subtype,
- holding type,
- gain/loss sign,
- maturity window,
- tax-completeness state,
- harvest flag/recommendation if authoritative.

No raw SQL filters.

## 22. Lot table

Required columns:

- lot ID,
- instrument,
- ISIN,
- acquisition date,
- quantity,
- remaining quantity,
- cost basis,
- market value,
- unrealized gain/loss,
- holding days,
- holding type,
- LTCG date,
- days to LTCG,
- tax if sold,
- after-tax gain,
- alpha/benchmark context,
- completeness/harvest status.

Use bounded pagination/virtualization if lot counts are large.

## 23. Lot detail

Detail must show:

- canonical lot identity,
- acquisition,
- quantity/cost basis,
- valuation,
- return/benchmark context,
- holding-period/tax state,
- tax-if-sold,
- lineage/evidence links where available.

Do not recalculate FIFO provenance.

## 24. Lot selection / cross-filter

Visual selection filters the lot table locally.

Examples:

- maturity bucket -> matching lots,
- asset class -> lots,
- LTCG/STCG -> lots.

Selection must be visible and resettable.

## 25. Information preservation

Current builders map:

- holding type split -> LOT-V01,
- days to LTCG -> V02/V03,
- lot gain/loss by class -> V04,
- alpha scatter -> V05,
- pre-vs-after-tax -> V06,
- tax-if-sold -> V07,
- maturity ladder -> V02/V08,
- LTCG gauge -> KPI LOT-04/06 or compact progress indicator,
- harvest recommendation -> Phase 37.

No lot question lost.

## 26. Tax-completeness semantics

Every lot tax visual must distinguish:

- complete estimate,
- incomplete estimate,
- unavailable estimate.

Never sum null tax values as zero without a separate missing-count/completeness indicator.

## 27. Performance

Summary/maturity visuals use a lot summary query.

Full lot rows are paginated/bounded.

Lot detail loads on selection.

CSV/export streams independently.

## 28. Tests

- STCG/LTCG classification fidelity,
- days-to-LTCG,
- already mature,
- future maturity,
- tax null/incomplete,
- pre/after-tax arithmetic,
- maturity buckets,
- pagination/filtering,
- lot detail.

## 29. Drill contract

Every lot-oriented visual drills through typed lot identifiers and current filter context.

Required mappings:
- maturity ladder -> selected lot detail,
- tax-if-sold ranking -> selected lot detail,
- asset-class gain/loss -> filtered lot table,
- holding-type composition -> filtered lot table,
- maturity bucket -> filtered lot table.

The detail view must preserve the originating period/filter context and provide a clear reset/back action.

No chart click constructs SQL or reconstructs FIFO state.

## 30. Responsive layout

Wide desktop:
- maturity ladder receives the dominant width,
- composition/distribution visuals may pair,
- lot table spans full width.

Standard laptop:
- maturity ladder and alpha/pre-tax views stack when labels become dense.

Narrow layout:
- all charts stack,
- maturity ladder becomes vertically taller,
- lot table scrolls horizontally,
- detail opens as a full-height drawer/dialog,
- no tax-completeness or maturity field is removed.

## 31. Acceptance criteria

- [ ] lot KPI set implemented;
- [ ] holding-type composition implemented;
- [ ] maturity ladder implemented;
- [ ] days-to-LTCG distribution implemented;
- [ ] gain/loss by class implemented;
- [ ] alpha context implemented;
- [ ] pre/post-tax implemented;
- [ ] tax-if-sold ranking implemented;
- [ ] maturity buckets implemented;
- [ ] lot filters/table/detail implemented;
- [ ] null tax semantics preserved;
- [ ] FIFO/lot methodology not duplicated;
- [ ] current lot analytics preserved;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 32. Completion evidence

Provide:

- lot field/source matrix,
- maturity bucket definitions,
- old/new visual preservation map,
- tax completeness tests,
- pagination/query report,
- screenshots.

## 33. Non-goals

Do not generate transaction instructions.

This phase exposes lot economics and maturity context only.
