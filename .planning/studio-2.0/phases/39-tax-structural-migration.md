# Phase 39 - Tax Structural Migration

Status: **Implementation specification**
Estimated implementation effort: **M | 2-3 focused engineering days (FED)**
Batch: **5 - Specialist workbenches**
Depends on: **Phase 38; Gate B passed**
Primary code ownership: **analytics/tax + visualization/domains/tax + presentation/pages/tax**
Change type: **behaviour-preserving structural migration**
Must preserve: **FY overview, income-head breakdown, reconciliation, events, harvesting context, historical parameters and report compatibility**

## 1. Objective

Migrate Tax into the Studio 2.0 architecture without changing PFETL tax methodology.

This phase decomposes the current Tax page/service/query/chart surface into explicit subdomains so Phases 40-42 can enrich the product without reintroducing a monolithic design.

Tax remains explicitly indicative / estimated and not a statutory tax engine.

## 2. Current-state analytical baseline

Tax 1.2.4 exposes four major jobs:

1. FY Overview & Exposure
2. Income Head Breakdown
3. Reconciliation & Audit
4. Tax Events & Harvesting

Authoritative surfaces include:

- gold.tax_financial_year_summary
- gold.tax_income_breakdown
- gold.tax_reconciliation
- silver.fact_tax_events
- silver.ref_financial_year_parameters
- investment lot outputs for unrealized/harvesting context

Current visual questions include FY trends, liability/composition, indicative exposure, income-head/source breakdowns, reconciliation bridges, completeness/readiness, event timelines, harvesting exposure, multi-FY comparison, effective-rate analysis, quadrant views and head/subhead Sankey flow.

All useful analytical questions must remain available.

## 3. Current structural baseline

Current ownership is spread across:

- analytics/tax.py
- analytics/tax_models.py
- analytics/tax_queries.py
- pages/tax.py
- ui/charts_tax.py

Known debt:

- Tax models depend on generic Overview KPI contracts.
- Tax queries depend on Overview coercion/table helpers.
- TaxFYSummarySnapshot contains raw dictionary rows.
- The page owns broad local tab/loading/render state.
- Visual builders use the legacy raw Plotly dictionary contract.
- Tax harvesting consumes Investments lot models directly instead of a bounded cross-domain contract.

## 4. Target analytics package

~~~text
analytics/tax/
├── __init__.py
├── models.py
├── service.py
├── position/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── reconciliation/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── events/
│   ├── models.py
│   ├── queries.py
│   └── service.py
└── harvesting/
    ├── models.py
    └── service.py
~~~

A thin top-level TaxAnalytics facade may remain.

## 5. Target visualization package

~~~text
visualization/domains/tax/
├── position.py
├── composition.py
├── reconciliation.py
├── events.py
└── harvesting.py
~~~

Generic waterfall, Sankey, quadrant and heatmap primitives remain in visualization/primitives.

## 6. Target presentation package

~~~text
presentation/pages/tax/
├── __init__.py
├── page.py
├── position.py
├── reconciliation.py
├── events.py
├── harvesting.py
└── dialogs.py
~~~

## 7. Authoritative Tax workspace structure

After migration the tabs are:

1. Tax Position
2. Reconciliation
3. Events & Readiness
4. Investment Tax Context

Income Head Breakdown remains a major section inside Tax Position rather than an independent architecture owner.

## 8. Tax ownership boundary

Tax owns:

- consolidated FY tax position
- ledger income vs investment gain/loss context
- income head/subhead/source composition
- tax credits
- estimated ledger tax
- estimated investment tax as a consolidated input
- indicative total liability/payable
- readiness/completeness
- ledger vs quant reconciliation
- canonical tax events
- financial-year parameter/rules display
- consolidated harvesting context

Tax does not own:

- Household income classification methodology
- Investment FIFO/lot methodology
- investment tax-if-sold calculation
- statutory filing calculation
- tax advice

## 9. Cross-domain contract with Investments

Tax consumes a bounded investment-tax context containing:

- harvest lots
- maturing lots
- total harvestable loss
- total tax-if-sold
- as-of date
- completeness

Tax must not import Investments page/visualization code.

If a direct analytics dependency creates circular ownership, introduce a typed shared application contract rather than a cross-page import.

## 10. Typed Tax position contracts

Replace raw FY summary dictionaries with typed records for:

- current FY summary
- prior FY summary
- multi-FY summary
- FY parameter set
- income breakdown
- source/head aggregation
- estimate completeness

No prior_fy_row dictionary contract.

No all_fy_rows tuple of dictionaries.

## 11. Null and completeness migration

Tax estimate fields must distinguish:

- real zero
- unavailable estimate
- missing estimate
- incomplete total

A partial known sum may display only with explicit partial/known-estimate wording.

Do not coerce missing tax to zero for rendering.

## 12. FY parameter contract

TaxFYParameters remains historical-rules context and includes:

- FY dates
- debt-MF cutoff
- inflation and risk-free rate
- listed/unlisted equity LTCG/STCG
- gold rates
- debt-MF rates
- other/default rates
- ordinary-income estimate rate

The page displays these as methodology/provenance.

Studio does not reapply them to calculate liability.

## 13. Reconciliation contract

Preserve typed fields for:

- ledger tax event amount
- non-taxable exclusions
- investment-ledger exclusions
- quant realized gain/loss
- investment tax
- ledger tax
- credits
- net payable
- source difference
- event counts
- missing estimates
- check-required count

Phase 41 enriches representation.

## 14. Event contract

Preserve canonical TaxEvent fields:

- tax event ID
- FY
- date
- source type and ID
- income head
- tax subhead
- amount
- applied rate
- estimated tax
- status and reason
- ISIN
- lot ID

Event queries remain parameterized and bounded.

## 15. Query ownership

Position queries own:

- available FYs
- current/prior FY summary
- all-FY summaries
- FY parameters
- income breakdown

Reconciliation queries own gold.tax_reconciliation.

Event queries own silver.fact_tax_events.

Harvesting consumes typed investment-tax context and does not duplicate tax SQL.

## 16. Decouple Overview helpers

Tax must stop depending on Overview private coercion/table helpers.

Move truly generic helpers into the shared data/typing layer already established by earlier phases.

Do not replicate them inside Tax.

## 17. Visualization migration

Every current Tax chart builder is mapped into visualization/domains/tax.

Use shared primitives for:

- waterfalls/bridges
- Sankey
- quadrant/scatter
- trends/rankings
- completeness matrices

Return the typed FigureSpec contract.

## 18. Presentation migration

The Tax page becomes composition-focused and must preserve the shared Phase-16 responsive shell and Phase-17 typed interaction boundary during migration. Structural migration must not retain page-local breakpoint rules or raw framework event payloads.

The route-level composition becomes:

~~~text
render_tax_header_and_disclaimer
render_tax_position_tab
render_tax_reconciliation_tab
render_tax_events_tab
render_tax_investment_context_tab
~~~

No raw Plotly construction.

No direct DB readers.

## 19. Indicative disclaimer

The workspace-level disclaimer remains mandatory.

Required meaning:

Indicative / estimated, derived from PFETL rules and estimate-completeness metadata; not statutory filing advice.

Do not repeat the full disclaimer on every card.

## 20. Historical run/rules semantics

When viewing a historical PFETL run:

- use that run's tax outputs
- show that run's settings/rules snapshot
- never substitute current disk rules

## 21. Report compatibility

Existing tax_position_review and investment-tax reports must continue to resolve.

During migration:

- update source imports
- preserve stable report source IDs until Phase 47 maps/supersedes them
- do not introduce report-only tax calculations

## 22. Performance

Initial Tax Position loads:

- FY summary
- income breakdown
- parameters

Reconciliation, Events and Investment Context lazy-load on tab activation.

Event tables remain bounded.

## 23. Testing matrix

Cover:

- current FY
- prior FY
- no prior FY
- complete estimates
- partial estimates
- all missing estimates
- credits
- negative investment gain/loss
- historical rules
- no-run/locked/empty
- event filters
- report source parity

## 24. Documentation

Use PFETL Core convention:

- NumPy-style public API docstrings
- Owns / Does not own package and architecture-significant module blocks

## 25. Acceptance criteria

- [ ] Tax package decomposed by analytical job
- [ ] raw FY dictionaries replaced with typed records
- [ ] Overview helper coupling removed
- [ ] investment harvesting contract bounded
- [ ] four authoritative Tax tabs established
- [ ] all current chart questions mapped
- [ ] indicative disclaimer preserved
- [ ] estimate null/completeness semantics improved
- [ ] historical rules/run semantics preserved
- [ ] events remain parameterized and bounded
- [ ] report compatibility preserved
- [ ] page has no SQL or raw Plotly construction
- [ ] no internal Any introduced
- [ ] Core documentation convention applied
- [ ] full quality gate passes

## 26. Completion evidence

Provide:

- before/after Tax tree
- model migration matrix
- chart preservation matrix
- cross-domain ownership matrix
- complete/partial/missing estimate fixture tests
- historical rules test
- initial/lazy query-count report
- report parity result

## 27. Non-goals

Do not change tax methodology or rates.

Phase 39 creates the typed Tax substrate. Phases 40-42 redesign the analytical experience.
