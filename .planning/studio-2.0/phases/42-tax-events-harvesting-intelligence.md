# Phase 42 - Tax Events & Harvesting Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-3.5 focused engineering days (FED)**
Batch: **5 - Specialist workbenches**
Depends on: **Phase 41**
Primary analytical question: **Which tax events make up the FY position, which require review, and what investment-tax context is relevant?**
Primary sources: **silver.fact_tax_events + typed Investment Tax context from Phases 36-38**

## 1. Objective

Complete Tax with record-level event intelligence, review readiness and consolidated investment-tax context.

Every consolidated Tax number should be traceable to event populations, source/status context and, where relevant, linked investment lot/ISIN evidence.

## 2. Section order

~~~text
1. Event / Readiness KPIs
2. Event Timeline
3. Status / Review Queue
4. Head / Subhead / Source Composition
5. Applied-Rate Context
6. Cumulative Event Trend
7. Investment Tax Context
8. Tax Event Table
9. Event Detail / Evidence Links
~~~

## 3. KPI TAXEV-01: Tax Event Count

- Integer
- Active FY/filter scope

## 4. KPI TAXEV-02: Ready Count

- Integer
- Source tax status

## 5. KPI TAXEV-03: Check Required Count

- Integer
- Drill to review queue

## 6. KPI TAXEV-04: Event Amount

- Currency
- Sum selected events
- Preserve negative values

## 7. KPI TAXEV-05: Known Estimated Tax

- Sum only non-null estimated_tax values
- Currency
- Always show missing-estimate count alongside

## 8. KPI TAXEV-06: Missing Estimate Count

- Integer
- Warning/attention state
- Never rendered as zero unless the count truly is zero

## 9. KPI TAXEV-07: Source-Type Count

- Distinct source types represented
- Context metric only

## 10. KPI TAXEV-08: Investment Tax Context

Compact cross-domain summary:

- total tax-if-sold
- harvestable loss/savings
- near-maturity lots

Label as investment context, not current Tax payable.

## 11. Visual TAXEV-V01: Event Timeline

- x: event date
- y: event amount
- color: source type or status

Tooltip:

- event ID
- amount
- estimated tax
- income head
- tax subhead
- tax status/reason
- source ID

Dense periods may aggregate to day/month only when exact event count remains available.

## 12. Visual TAXEV-V02: Event Status by Source

Stacked bars:

- x: source type
- stack: tax status
- value: event count

Purpose:

Which sources contain the review queue?

## 13. Visual TAXEV-V03: Event Amount by Tax Subhead

Ranked diverging bars.

Tooltip:

- signed amount
- event count
- known estimated tax
- missing estimate count

## 14. Visual TAXEV-V04: Cumulative Event and Tax Trend

Use two compatible panels/small multiples:

- cumulative event amount
- cumulative known estimated tax

Do not overload one axis when magnitudes differ materially.

## 15. Visual TAXEV-V05: Applied Rate Distribution

This is a confirmed consumer of the Phase-14 distribution extension.

Use a histogram over events with non-null applied_rate.

Rules:

- deterministic bins
- percentage-point units
- null applied rates excluded with count disclosed
- no inference of statutory correctness

## 16. Visual TAXEV-V06: Head / Rate Relationship

Scatter/quadrant by head/subhead.

- x: aggregate event amount
- y: authoritative/known effective applied rate
- bubble size: event count

Zero-denominator or incomplete-rate rows do not receive fabricated rates.

## 17. Visual TAXEV-V07: Source -> Head -> Subhead Flow

Sankey for non-negative flow populations.

Negative/loss events are excluded from negative links and represented separately or via an explicitly documented absolute-flow treatment.

## 18. Investment Tax Context section

Reuse Phase 37 outputs:

- Tax If Sold
- Harvestable Loss
- Harvestable Savings
- LTCG-Eligible Value
- Near-Maturity STCG Value
- Estimate Completeness

Do not duplicate the full Phase-37 candidate workspace.

Provide navigation into Investments.

## 19. Visual TAXEV-V08: Harvesting Exposure Summary

Grouped bars:

- known tax-if-sold
- harvestable loss
- harvestable savings

Do not stack these into one total.

## 20. Visual TAXEV-V09: Holding-Type / Maturity Context

Use one compact representation:

- 100% holding-type composition, or
- maturity buckets when timing is more informative

The exact choice follows available Phase-36/37 snapshot fields and is recorded in implementation evidence.

## 21. Event filter contract

Typed filters:

- source type
- income head
- tax subhead
- tax status
- text search
- estimate availability where supported
- ISIN/lot where supported

No raw SQL predicates from presentation.

## 22. Event table

Columns:

- event date
- event ID
- source type
- source ID
- income head
- tax subhead
- event amount
- applied rate
- estimated tax
- status
- status reason
- ISIN
- lot ID

Pagination/bounding is mandatory.

## 23. Event detail

Show:

- canonical event fields
- FY/rules context
- source reference
- estimate state
- linked ISIN/lot

Provide lot/evidence navigation when factual links exist.

Do not imply documentary evidence where only identifiers exist.

## 24. Review queue

Check Required events receive a dedicated filtered view.

Display Core status reason.

Do not invent remediation.

## 25. Information preservation

Current mappings:

- event timeline -> TAXEV-V01
- status/source -> V02
- subhead -> V03
- cumulative -> V04
- head/rate quadrant -> V06
- head Sankey -> V07
- harvesting exposure -> V08
- harvesting holding -> V09

## 26. Responsive layout

Wide:

- KPI/readiness strip
- V01 full width
- V02/V03 paired
- V04/V05 paired
- V06/V07 paired
- investment-context visuals paired
- table full width

Narrow:

- all visuals stack
- histogram/quadrant get taller
- Sankey full width and taller
- event table scrolls horizontally
- review status remains visible

## 27. Performance

Event table is bounded.

Aggregate visuals use grouped queries or one typed event-summary snapshot, not unbounded full-event materialization.

Investment context reuses Phase-37 cache/snapshot.

## 28. Tests

Cover:

- Ready and Check Required
- missing estimated tax
- negative event amount
- null applied rate
- histogram eligibility/binning
- Sankey negative handling
- filters/search
- linked ISIN/lot
- unavailable investment context
- historical FY rules

## 29. Tax workspace completion gate

At Phase 42:

- Tax Position complete
- Reconciliation complete
- Events complete
- Investment context integrated
- every Tax 1.2.4 analytical question mapped
- report-source compatibility retained for Phase 47

## 30. Acceptance criteria

- [ ] event/readiness KPI set implemented
- [ ] timeline implemented
- [ ] status/source view implemented
- [ ] subhead view implemented
- [ ] cumulative trend implemented
- [ ] applied-rate histogram implemented
- [ ] head/rate relationship implemented
- [ ] source/head/subhead flow implemented safely
- [ ] investment context integrated without duplicate methodology
- [ ] event table/detail/review queue implemented
- [ ] current event/harvest analytics preserved
- [ ] event queries bounded
- [ ] query budget passes
- [ ] visual regression passes
- [ ] full quality gate passes

## 31. Completion evidence

Provide:

- event/source contract matrix
- histogram bin contract
- negative-flow Sankey rule
- Tax-to-Investments boundary proof
- old/new visual mapping
- review-queue fixtures
- screenshots
- query-count report

## 32. Non-goals

Do not issue tax filing or investment-trade instructions.

This phase makes Tax explainable and traceable.
