# Phase 38 - Investment Realized, Reconciliation & Evidence Intelligence

Status: **Implementation specification**
Estimated implementation effort: **XL | 3.5-5 focused engineering days (FED)**
Batch: **4 - Wealth and Investments**
Depends on: **Phase 37**
Gate: **Core Financial Workbench Gate (Gate B)**
Primary analytical question: **What has actually been realized, does reconstructed investment history reconcile, and can market/benchmark/FX inputs be evidenced?**
Primary sources: **realized-event outputs, reconciliation outputs, market/benchmark/FX evidence surfaces and provenance**
Must preserve: **current realized, reconciliation and evidence depth**

## 1. Objective

Complete Investments with a forensic realized-performance and evidence workspace.

This phase owns three related but distinct concerns:

1. realized disposals and tax drag,
2. broker/reconstructed reconciliation,
3. market/benchmark/FX evidence and provenance.

It must make the analytical chain auditable without duplicating Core reconstruction logic.

## 2. Existing baseline

Current models already include:

- `RealizedEventFilter`,
- `RealizedEventRow`,
- `ReconciliationEventRow`,
- `ReconciliationGroupRow`,
- `RealizedReconciliationSnapshot`,
- `TradeLineageTrace`,
- `MarketObservationPoint`,
- `BenchmarkObservationPoint`,
- `FxObservationPoint`,
- `MarketEvidenceSnapshot`.

Current evidence builders include:

- realized FY P&L,
- realized tax drag,
- realized asset vs FX,
- realized tax-type composition,
- reconciliation cost adjustments,
- broker vs reconstructed quantity,
- price evidence,
- value evidence,
- benchmark evidence,
- FX evidence,
- normalized index,
- provenance/imputation bars.

All are preserved or improved.

## 3. Workspace structure

Recommended tabs/subsections:

~~~text
Realized
  - KPIs
  - FY realized P&L
  - tax drag
  - asset vs FX
  - event table

Reconciliation
  - status KPIs
  - quantity bridge
  - cost-basis adjustments
  - reconciliation groups/events
  - lineage

Market Evidence
  - price/value observations
  - benchmark observations
  - FX observations
  - normalized comparison
  - imputed/gap provenance
~~~

## 4. KPI REAL-01: Realized P&L

- Sum authoritative realized gain/loss over selected filter/FY scope.
- Currency.

## 5. KPI REAL-02: Realized LTCG P&L

- Currency.
- Core holding classification.

## 6. KPI REAL-03: Realized STCG P&L

- Currency.

## 7. KPI REAL-04: Estimated Realized Tax

- Sum authoritative estimated tax.
- Completeness badge.

## 8. KPI REAL-05: Net After-Tax Realized P&L

If estimated tax complete/known:

~~~text
realized gain/loss - estimated tax
~~~

Label indicative.

If incomplete:

- display known/partial state or unavailable according to chosen completeness contract.

## 9. KPI REAL-06: Realized FX P&L

- authoritative FX component.

## 10. KPI RECON-01: Reconciliation Group Count

- number of groups in active scope.

## 11. KPI RECON-02: Quantity Adjustment Total

Aggregate absolute and signed quantity adjustment separately where useful.

Do not hide offsetting mismatches by only summing signed values.

## 12. KPI RECON-03: Cost-Basis Adjustment

- signed currency total,
- plus absolute adjustment amount in tooltip.

## 13. KPI RECON-04: Clean Reconciliation Share

If status field exists:

- percentage groups with no quantity/cost adjustment.

If no explicit status, derive from exact adjustment zero/tolerance with documented display rule.

## 14. Visual REAL-V01: Realized P&L by FY

Chart type:

- stacked bars:
  - LTCG P&L,
  - STCG P&L,
  - other holding/tax type where present.

Tooltip:

- FY,
- realized P&L,
- proceeds,
- tax.

## 15. Visual REAL-V02: Realized Tax Drag

Chart type:

- paired horizontal bars per top disposal:
  - realized P&L,
  - estimated tax.

Do not imply tax reduces losses in the same way as gains; negative/zero tax cases display faithfully.

## 16. Visual REAL-V03: Realized Asset vs FX P&L

Chart type:

- stacked bars by FY:
  - asset P&L,
  - FX P&L.

Use authoritative decomposition.

## 17. Visual REAL-V04: Sale Proceeds by Tax / Holding Type

Current donut may be replaced by:

- 100% stacked bars by FY or tax type,

if that communicates composition more precisely.

If only one period and few categories, donut remains acceptable.

The phase must choose one exact representation based on available FY grain and document it.

## 18. Realized event table

Columns:

- disposal date,
- instrument/ISIN,
- quantity,
- sale proceeds,
- cost basis,
- realized gain/loss,
- asset P&L,
- FX P&L,
- holding type,
- tax type,
- estimated tax,
- completeness,
- event/source identifiers.

Filters:

- FY,
- instrument,
- holding type,
- tax type,
- gain/loss sign.

## 19. Visual RECON-V01: Broker vs Reconstructed Quantity

Grouped horizontal bars for groups with non-zero adjustment.

Show:

- broker quantity,
- reconstructed quantity,
- difference.

Sort by absolute difference.

## 20. Visual RECON-V02: Cost-Basis Adjustment

Diverging horizontal bars.

x:

- cost-basis adjustment.

Reference:

- zero.

Tooltip:

- broker/reconstructed basis,
- adjustment,
- instrument.

## 21. Visual RECON-V03: Reconciliation Status Matrix

Rows:

- instruments/groups.

Columns:

- quantity status,
- cost-basis status,
- event count,
- adjustment magnitude.

Use table/heatmap, not a synthetic score.

## 22. Reconciliation event table

Columns:

- event/group,
- instrument,
- broker qty,
- reconstructed qty,
- quantity adjustment,
- cost-basis adjustment,
- reason/status fields where Core emits them,
- lineage action.

## 23. Trade lineage

Show factual chain for selected event/group:

~~~text
source trade / broker record
  ↓
normalized transaction
  ↓
lot/reconstruction event
  ↓
reconciliation group
  ↓
realized/holding result
~~~

Only show links Core actually exposes.

Do not create inferred row lineage without evidence.

## 24. Market evidence section

Evidence is selected by instrument and date/window.

It must show separate evidence panels for:

- security price/value,
- benchmark,
- FX.

## 25. Visual EVID-V01: Closing Price vs Buy Price

Retain current builder.

Line:

- closing price,
- average buy price.

Markers:

- imputed observation,
- closure gap.

Tooltip:

- date,
- closing price,
- buy price,
- provenance status.

## 26. Visual EVID-V02: Closing Value vs Book Value

Area/line:

- closing market value,
- book value.

Purpose:

> How did market valuation diverge from invested/book basis?

## 27. Visual EVID-V03: Benchmark Observation

Line:

- benchmark price/index/return observation according to current evidence model.

Markers:

- imputed/gap provenance.

## 28. Visual EVID-V04: FX Observation

Line:

- authoritative FX rate used in valuation/performance.

Show source currency/base currency.

Markers:

- imputed/gap.

## 29. Visual EVID-V05: Normalized Asset / Benchmark Index

Retain current normalized-index analytical question.

Start both at 100 over selected evidence window.

This is a presentation normalization, not return methodology.

Tooltip:

- normalized asset,
- normalized benchmark,
- raw observation values where useful.

## 30. Visual EVID-V06: Evidence Provenance Summary

Bars/counts for:

- observed,
- imputed,
- closure-gap,
- missing.

Separate by:

- security price,
- benchmark,
- FX.

Purpose:

> How much of the performance evidence is direct versus filled/provenance-qualified?

## 31. Evidence table

For selected evidence stream:

- date,
- raw value,
- normalized/used value where applicable,
- source/provider,
- imputed flag,
- closure-gap flag,
- provenance identifier.

## 32. Imputation semantics

Studio does not decide whether imputation was valid.

It displays Core's provenance flags.

Never hide imputed points in a line without marker/tooltip context.

## 33. Missing evidence

Missing evidence != zero.

Display gap/unavailable state.

Do not connect lines across gaps if doing so would falsely imply observed continuity.

## 34. Cross-workspace links

- performance chart -> evidence at selected instrument/date,
- lot detail -> trade lineage,
- realized event -> reconciliation/evidence,
- reconciliation group -> lineage.

## 35. Export

Realized and reconciliation tables support filtered CSV export.

Evidence data export may be offered for selected instrument/window if current export architecture supports it.

Exports include provenance fields.

## 36. Performance

- realized summary query once per active scope,
- reconciliation loads on tab activation,
- evidence loads only for selected instrument/window,
- no market-evidence query for all holdings on initial Investments load.

## 37. Information preservation

Map every current evidence builder directly:

- FY realized P&L -> REAL-V01,
- tax drag -> REAL-V02,
- asset vs FX -> REAL-V03,
- tax-type donut -> REAL-V04 or improved stacked representation,
- recon adjustments -> RECON-V02,
- qty bridge -> RECON-V01,
- price -> EVID-V01,
- value -> EVID-V02,
- benchmark -> EVID-V03,
- FX -> EVID-V04,
- normalized index -> EVID-V05,
- provenance bar -> EVID-V06.

## 38. Testing

### Realized

- gain,
- loss,
- LTCG,
- STCG,
- tax complete/incomplete,
- FX component.

### Reconciliation

- exact match,
- quantity mismatch,
- cost mismatch,
- offsetting signed adjustments,
- tolerance/status.

### Evidence

- observed point,
- imputed point,
- closure gap,
- missing benchmark,
- missing FX,
- normalized-index start value,
- lineage present/absent.

## 39. Gate B requirements

Phase 38 closes the Core Financial Workbench Gate.

Before Gate B passes:

- Overview complete,
- Household complete,
- Wealth complete,
- Investments complete,
- all information-preservation matrices completed,
- domain architecture aligned with Phases 01-18,
- visual-regression coverage exists for core workspaces,
- performance/query budgets pass.

## 40. Gate B report

Create a Gate B report containing:

- analytical capability preservation summary,
- new analytical capability summary,
- domain query budgets,
- visual-regression status,
- architecture status,
- typing-debt trend,
- remaining compatibility shims,
- known deferred items assigned to Phases 39-48.

## 41. Interaction and drill contract

Required typed interactions:
- realized event -> realized detail and linked reconciliation/evidence,
- reconciliation group -> reconciliation events and trade lineage,
- evidence point -> observation metadata/provenance,
- normalized-index point -> corresponding raw asset/benchmark observation,
- imputed or closure-gap marker -> provenance detail.

Selections remain local to the active subsection unless explicit navigation is invoked.

Raw Plotly/NiceGUI event payloads are normalized through the Phase-17 interaction layer before any service call.

## 42. Responsive layout

Wide desktop:
- realized P&L/tax views pair where useful,
- reconciliation quantity/cost views pair,
- evidence price/value/benchmark/FX views use two-column analytical rows,
- event/evidence tables span full width.

Standard laptop:
- evidence charts stack whenever legends or provenance markers become cramped.

Narrow layout:
- all evidence and reconciliation visuals stack,
- normalized-index and provenance views use taller heights,
- tables scroll horizontally,
- lineage opens as a full-height detail surface,
- imputed/gap markers and completeness indicators remain visible.

## 43. Acceptance criteria

- [ ] realized KPI set implemented;
- [ ] FY realized P&L implemented;
- [ ] realized tax drag implemented;
- [ ] asset-vs-FX realized P&L implemented;
- [ ] tax/holding-type composition implemented;
- [ ] realized event table implemented;
- [ ] broker-vs-reconstructed quantity implemented;
- [ ] cost-basis adjustment implemented;
- [ ] reconciliation status matrix implemented;
- [ ] reconciliation event table implemented;
- [ ] trade lineage implemented factually;
- [ ] price evidence implemented;
- [ ] value evidence implemented;
- [ ] benchmark evidence implemented;
- [ ] FX evidence implemented;
- [ ] normalized index implemented;
- [ ] evidence provenance summary implemented;
- [ ] imputation/gap semantics preserved;
- [ ] current realized/evidence capability preserved;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] Gate B report produced;
- [ ] Gate B passes;
- [ ] full quality gate passes.

## 44. Completion evidence

Provide:

- realized source matrix,
- reconciliation invariant tests,
- lineage capability matrix,
- evidence provenance test fixtures,
- old/new visual preservation map,
- query-count report,
- screenshots,
- Gate B audit report.

## 45. Non-goals

Do not reconstruct broker history, FIFO, market prices, benchmarks or FX inside Studio.

This phase makes Core's investment evidence inspectable and auditable.
