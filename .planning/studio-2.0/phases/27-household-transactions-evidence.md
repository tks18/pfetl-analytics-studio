# Phase 27 - Household Transactions & Evidence

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-3.5 focused engineering days (FED)**
Batch: **3 - Overview and Household**
Depends on: **Phase 26**
Primary analytical question: **Which underlying records support the household analytics, and can I trace/export them safely?**
Primary sources: **Silver household transaction surfaces, transfer surfaces, source/evidence metadata**
Change type: **detail, evidence, lineage and drill enrichment**

## 1. Objective

Turn the Transactions tab into the authoritative record-level drill and evidence workspace for Household analytics.

This phase must provide:

- fast bounded transaction exploration,
- consistent Income/Expense/Transfer drill targets,
- typed transaction detail,
- evidence/source context,
- lineage,
- export,
- analytical reconciliation back to higher-level tabs.

The tab must remain a read-only analytical viewer.

## 2. Scope

Transactions covers:

- income transactions,
- expense transactions,
- transfers,
- combined household transaction view,
- transaction detail,
- source/evidence metadata,
- lineage,
- CSV export.

It does not own aggregated Income/Expense/Budget/Cashflow calculations.

## 3. Section order

~~~text
1. Transaction Context / Active Drill
2. Transaction Summary KPIs
3. Filter / Search Bar
4. Transaction Activity Visuals
5. Main Transaction Table
6. Detail Drawer/Dialog
7. Evidence / Lineage
8. Export
9. Reconciliation Context
~~~

## 4. Transaction query model

Create a typed `HouseholdTransactionQuery` or equivalent with:

- date range,
- transaction kind,
- category,
- subcategory,
- account,
- source,
- active/passive,
- taxability,
- core/non-core,
- search text,
- sort,
- page/limit,
- drill identifiers.

No raw SQL fragments supplied by presentation.

## 5. Pagination model

All transaction lists are bounded.

Required result model:

- rows,
- total matching rows if available efficiently,
- offset/page,
- page size,
- has next/previous.

Do not load all historical transactions into memory.

## 6. Transaction row model

Typed row should include where available:

- transaction ID,
- date,
- amount,
- kind,
- category,
- subcategory,
- description,
- account/source,
- destination account for transfer,
- active/passive,
- taxability,
- core/non-core,
- cash/non-cash,
- source file/system,
- lineage/evidence key.

Unknown nullable values remain null. Unknown categorical classifications render as `Unclassified`; the mapper must not convert null numeric/date values into categorical placeholders.

## 7. KPI TX-01: Matching Transaction Count

- count under active query,
- format integer.

## 8. KPI TX-02: Matching Amount

- signed or absolute depending transaction-kind semantics.
- If mixed kinds are selected, do not show a misleading single signed amount unless the combined semantic is explicit.

Preferred:
- inflow,
- outflow,
- transfer separately.

## 9. KPI TX-03: Date Coverage

Show:

- earliest matching date,
- latest matching date.

Useful for understanding filtered scope.

## 10. KPI TX-04: Evidence Coverage

If evidence linkage exists:

- percentage/count of matching rows with evidence/source references.

Do not invent evidence completeness if the source does not expose it.

## 11. Visual TX-V01: Daily Activity

Chart type:

- daily bars/lines.

Separate:

- income,
- expense,
- transfer volume.

Purpose:

> When are household transaction clusters occurring?

Click:

- applies date filter to table locally.

## 12. Visual TX-V02: Transaction Kind Volume

Chart type:

- grouped bars.

Buckets:

- Income,
- Expense,
- Transfer.

Show:

- amount,
- count.

Use separate axis/paired visuals if amount and count scales conflict.

## 13. Visual TX-V03: Category Activity

Chart type:

- ranked bars by currently selected kind.

For mixed kind view, avoid combining income and expense categories into misleading totals.

## 14. Visual TX-V04: Source / Account Activity

Ranked bars by:

- account,
- account type,
- source system and source file when those fields exist in the transaction contract.

Apply masking.

## 15. Main transaction table

The table uses a fixed canonical column set for the combined view and a documented kind-specific column set for Income, Expense and Transfer views. The default combined table includes:

- Date
- Kind
- Description
- Category
- Amount
- Account / Source
- Classification badges
- Evidence indicator
- Detail action

Numeric amount right-aligned.

Date sortable.

## 16. Column visibility

Allow user-friendly column configuration only if current component system supports it cleanly.

Do not create a complex saved-column system in this phase.

## 17. Search

Search may target:

- description,
- source,
- category,
- account labels,

only through safe parameterized query logic.

No arbitrary SQL.

## 18. Sort

Whitelist sortable columns.

Do not interpolate unvalidated sort expressions.

## 19. Transaction detail

Detail drawer/dialog must show:

### Canonical fields

- ID,
- date,
- amount,
- kind,
- category/classifications,
- accounts/source/destination.

### Analytical context

- active/passive,
- taxability,
- core/non-core,
- cash/non-cash.

### Source/evidence

- source system/file,
- row/source identifier,
- evidence record/link where available,
- PFETL run/provenance context.

### Raw fields

Only expose bounded typed raw fields where they are useful for forensic inspection.

Do not dump arbitrary internal blobs without labels.

## 20. Evidence model

Evidence presentation should clearly distinguish:

- evidence exists,
- evidence not available,
- evidence reference missing,
- source metadata only.

Do not imply documentary evidence where only lineage metadata exists.

## 21. Lineage

Show a compact path where available:

~~~text
Source
  -> Bronze/Silver record
  -> Household transaction
  -> Gold analytical contribution
~~~

Do not attempt a fake row-level Gold lineage if Core does not retain that link.

Use only evidence actually available.

## 22. Cross-tab drill contract

Phases 23-26 drill into Transactions using typed filters.

Examples:

### Income source click

- kind = income,
- source/category = selected value,
- period inherited.

### Expense category click

- kind = expense,
- category = selected,
- period inherited.

### Transfer click

- kind = transfer,
- source/destination filter,
- period inherited.

### Budget variance click

- kind based on variance category,
- budget/category context.

No drill constructs SQL directly.

## 23. Drill breadcrumbs

When arriving from another tab, show:

- origin,
- active drill filter,
- clear/reset action.

Users must understand why the table is filtered.

## 24. Export

CSV export must:

- honor active filters,
- honor selected transaction kind,
- use streaming/file export path,
- include stable canonical columns,
- not require rendering all rows in UI.

For very large exports, display progress/working state according to current runtime capability.

## 25. Export provenance

Where practical include metadata in filename or side metadata:

- profile,
- selected period,
- export date,
- transaction kind.

Do not expose secrets/path-sensitive values.

## 26. Security/privacy

Mask sensitive account identifiers according to existing Studio rules.

Do not expose:

- secret tokens,
- credentials,
- full sensitive paths unnecessarily.

Evidence paths may be shown in the local detail view when already available from PFETL metadata. CSV/export outputs must omit or sanitize machine-specific absolute paths and must never include credentials or secret-bearing locations.

## 27. Reconciliation context

Transactions tab may show a compact reconciliation strip:

- matching income total vs Income tab total,
- matching expense total vs Expense tab total,
- transfer total,
- active filters.

Only compare totals when filter semantics are equivalent.

Do not claim mismatch if the current table query is narrower than the aggregate mart.

## 28. Query performance

Required:

- server-side filter,
- bounded page,
- indexed/efficient query where possible,
- no full table materialization for count+page if avoidable.

If exact total count is expensive, allow bounded/estimated count only if clearly labeled. Prefer exact count when performant.

## 29. Cache policy

Do not cache huge transaction pages globally.

Small query pages may use short-lived cache if beneficial.

Export streams should not populate analytical query cache.

## 30. Empty state

Differentiate:

- no transactions in period,
- no matches for filters,
- source surface unavailable,
- incompatible schema,
- locked warehouse.

## 31. Tests

### Query safety

- filters parameterized,
- sort whitelist,
- search safe,
- pagination bounds.

### Drill

- Income drill,
- Expense drill,
- Budget drill,
- Cashflow/Transfer drill.

### Detail

- full record,
- missing optional fields,
- evidence present/absent.

### Export

- active filters honored,
- large streaming export path,
- stable columns.

### Reconciliation

- matching totals under equivalent filters,
- no false comparison under narrower filters.

## 32. Visual regression

Capture:

- default table,
- active drill breadcrumb,
- evidence drawer,
- empty filter result,
- narrow layout.

## 33. Information preservation

Preserve all current:

- combined household transaction view,
- income/expense/transfer filtering,
- transaction detail,
- CSV export,
- Silver drill/evidence fields.

Improve structure but do not reduce forensic depth.

## 34. Responsive layout

Wide desktop:
- filter/search controls remain on one or two compact rows,
- activity visuals can pair when both retain readable axes,
- the main transaction table spans the full workspace width.

Standard laptop:
- activity visuals stack when table/filter width would be compromised,
- table remains the primary full-width element.

Narrow layout:
- summary KPIs wrap to one or two columns,
- filters collapse into a compact drawer/stack,
- activity visuals stack,
- the transaction table scrolls horizontally,
- detail/evidence opens as a full-height drawer/dialog.

No canonical transaction field, evidence state, or active drill breadcrumb is removed for narrow screens.

## 35. Acceptance criteria

- [ ] typed transaction query model exists;
- [ ] bounded pagination implemented;
- [ ] typed transaction row model exists;
- [ ] summary KPIs implemented;
- [ ] daily activity visual implemented;
- [ ] transaction-kind volume implemented;
- [ ] main table standardized;
- [ ] detail drawer/dialog enriched;
- [ ] evidence state explicit;
- [ ] lineage shown only where factual;
- [ ] cross-tab drills implemented;
- [ ] drill breadcrumb/reset implemented;
- [ ] export honors filters and streams;
- [ ] privacy/masking preserved;
- [ ] reconciliation context truthful;
- [ ] current transaction capability preserved;
- [ ] query/performance tests pass;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 36. Completion evidence

Provide:

- transaction query contract,
- drill mapping matrix,
- evidence/lineage capability matrix,
- export test output,
- pagination/query performance report,
- old/new capability preservation matrix,
- screenshots.

## 37. Non-goals

Do not turn Studio into a transaction-entry or editing application.

PFETL Household/Core remain the source pipeline. Studio remains read-only analysis and evidence consumption.
