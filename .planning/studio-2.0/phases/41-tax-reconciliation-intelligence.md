# Phase 41 - Tax Reconciliation Intelligence

Status: **Implementation specification**
Estimated implementation effort: **M | 2-3 focused engineering days (FED)**
Batch: **5 - Specialist workbenches**
Depends on: **Phase 40**
Primary analytical question: **Do ledger-derived tax events and quantitative investment/tax outputs reconcile, and where are the differences?**
Primary source: **gold.tax_reconciliation**

## 1. Objective

Turn Tax Reconciliation into an audit-style workspace that explains:

- ledger tax-event base
- legitimate exclusions
- investment-ledger exclusions
- quant realized gain/loss
- estimated ledger tax
- estimated investment tax
- credits
- source differences
- event counts
- missing estimates
- Check Required items

Studio never repairs a difference. It explains it.

## 2. Section order

~~~text
1. Reconciliation KPIs
2. Ledger Adjustment Bridge
3. Ledger vs Quant Comparison
4. Liability / Credit Reconciliation
5. Tax Subhead Difference Matrix
6. Completeness / Exceptions
7. Reconciliation Table
8. Drill to Tax Events
~~~

## 3. KPI TAXREC-01: Ledger Tax Event Amount

- Format: currency
- Scope: selected FY and active tax-subhead filters
- Source: ledger_tax_event_amount

## 4. KPI TAXREC-02: Non-Taxable Exclusions

- Format: currency
- Show excluded event count
- Treat as legitimate exclusion, not an error

## 5. KPI TAXREC-03: Investment-Ledger Exclusions

- Format: currency
- Show event count
- Explain that investment events may be excluded to prevent double counting against quant-investment results

## 6. KPI TAXREC-04: Quant Realized Gain/Loss

- Format: currency
- Preserve negative realized losses
- Source: quant_realized_gain_loss

## 7. KPI TAXREC-05: Investment Source Difference

- Format: currency
- Source: investment_source_difference_inr
- Reference: zero only when source semantics define a reconciliation relationship
- Tooltip explains compared sources

## 8. KPI TAXREC-06: Estimated Ledger Tax

- Format: currency
- Completeness badge mandatory

## 9. KPI TAXREC-07: Estimated Investment Tax

- Format: currency
- Completeness badge mandatory

## 10. KPI TAXREC-08: Tax Credits

- Format: currency
- Preserve sign semantics

## 11. KPI TAXREC-09: Indicative Net Tax Payable

- Format: currency
- Total-estimate completeness visible

## 12. KPI TAXREC-10: Check Required Count

- Format: integer
- Drill to Tax Events filtered to matching FY/subhead/status

## 13. Visual TAXREC-V01: Ledger Adjustment Bridge

Use a waterfall/bridge over:

1. Ledger Tax Event Amount
2. Less Non-Taxable Exclusions
3. Less Investment-Ledger Exclusions
4. Closing comparable ledger amount only if Core exposes a mathematically equivalent target

If the closing comparable amount does not exist, title the chart Ledger Tax Event Adjustments and stop after the adjustment steps.

Do not manufacture an equality.

## 14. Visual TAXREC-V02: Ledger vs Quant by Tax Subhead

Grouped/diverging bars by tax subhead.

Series:

- ledger event amount
- quant realized gain/loss

Methodology must state that the measures may represent different economic bases.

Do not imply equality where Core does not.

## 15. Visual TAXREC-V03: Investment Source Difference

Diverging horizontal bars.

- y: tax subhead
- x: investment source difference
- sort: absolute difference descending
- zero reference line

Tooltip:

- source difference
- ledger amount
- quant amount
- event counts
- completeness

## 16. Visual TAXREC-V04: Liability Composition

Grouped bars by subhead:

- estimated ledger tax
- estimated investment tax
- tax credits

Tooltip:

- missing-estimate counts
- completeness
- net payable context

## 17. Visual TAXREC-V05: Reconciliation YoY

Use small multiples when units differ:

Panel A:
- investment source difference by FY

Panel B:
- Check Required count by FY

Panel C:
- total indicative liability by FY

Do not place currency and count series on an overloaded axis.

## 18. Visual TAXREC-V06: Reconciliation Completeness Matrix

Rows:

- tax subhead

Columns:

- ledger estimate complete
- investment estimate complete
- total estimate complete
- missing ledger count
- missing investment count
- Check Required count

Use table/heatmap semantics.

## 19. Visual TAXREC-V07: Event Population Context

Grouped or stacked bars by tax subhead for:

- ledger event count
- quant event count
- credit event count
- Check Required count

Do not stack categories into a total unless they are mutually exclusive.

## 20. Reconciliation table

Columns:

- tax subhead
- ledger event amount
- non-taxable exclusions
- investment-ledger exclusions
- quant realized gain/loss
- investment source difference
- estimated ledger tax
- estimated investment tax
- tax credits
- net payable
- ledger missing estimate count
- investment missing estimate count
- ledger/quant/credit event counts
- Check Required count

## 21. Reconciliation status

No synthetic score.

Allowed statuses:

- Within authoritative tolerance
- Difference present
- Estimate incomplete
- Check Required
- Unavailable

Tolerance is named, documented and tested.

## 22. Drill behavior

Tax-subhead/difference selection opens Tax Events with:

- FY
- tax subhead
- relevant status filter

Investment-source differences may additionally navigate to Phase 38 realized/reconciliation evidence.

## 23. Cross-domain boundary

Tax Reconciliation owns consolidated tax-source reconciliation.

Investment Reconciliation owns broker-vs-reconstructed investment history.

The two workspaces link, but do not merge their methods or DTOs.

## 24. Null semantics

- missing estimate != zero
- missing quant source != exact reconciliation
- no comparable source != zero difference
- unavailable status remains explicit

## 25. Responsive layout

Wide:

- KPI strip
- V01 full width
- V02/V03 paired
- V04/V06 paired
- V05/V07 paired
- table full width

Narrow:

- all charts stack
- matrix/table scroll horizontally
- waterfall receives taller viewport
- Check Required state remains visible

## 26. Performance

One current-FY reconciliation snapshot supports all current-FY visuals/table.

A separate bounded all-FY query supports V05.

Tax-event rows load only when drilled.

## 27. Tests

Cover:

- legitimate exclusions
- exact/within-tolerance difference
- positive/negative source difference
- missing ledger estimate
- missing investment estimate
- Check Required
- negative realized loss
- drill mapping
- historical comparison

## 28. Information preservation

Map current reconciliation builders:

- recon bridge -> TAXREC-V01
- recon liability -> TAXREC-V04
- recon YoY -> TAXREC-V05
- completeness -> TAXREC-V06
- reconciliation table -> enriched table

## 29. Acceptance criteria

- [ ] reconciliation KPI set implemented
- [ ] ledger adjustment bridge avoids false equality
- [ ] ledger-vs-quant comparison implemented
- [ ] source-difference view implemented
- [ ] liability composition implemented
- [ ] YoY reconciliation implemented
- [ ] completeness matrix implemented
- [ ] event population context implemented
- [ ] reconciliation table implemented
- [ ] null/difference semantics truthful
- [ ] Tax/Investment reconciliation boundary preserved
- [ ] event drills implemented
- [ ] current reconciliation analytics preserved
- [ ] query budget passes
- [ ] visual regression passes
- [ ] full quality gate passes

## 30. Completion evidence

Provide:

- reconciliation field matrix
- bridge relationship proof
- tolerance rule
- old/new visual mapping
- difference/null fixture results
- screenshots
- query-count report

## 31. Non-goals

Do not adjust or repair Core reconciliation outputs inside Studio.

This workspace is diagnostic and evidential.
