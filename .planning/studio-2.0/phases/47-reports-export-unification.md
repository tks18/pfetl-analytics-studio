# Phase 47 - Reports & Export Unification

Status: **Implementation specification**
Estimated implementation effort: **XL | 4-6 focused engineering days (FED)**
Batch: **5 - Specialist workbenches**
Depends on: **Phase 46**
Gate: **Functional Completion Gate (Gate C)**
Primary code ownership: **reports + presentation/pages/reports + exporter adapters**
Change type: **architecture unification + report UX/export hardening**
Must preserve: **15 built-in reports, custom reports, run-pinned provenance, PDF/PPTX/XLSX/CSV/PNG/SVG exports, saved views and report history**

## 1. Objective

Unify Reports with the Studio 2.0 analytical and visualization architecture.

After this phase:

- reports use the same typed analytics contracts as pages
- charts use the same FigureSpec contracts as pages
- report templates never reconstruct financial calculations
- exporters consume exporter-neutral rendered blocks
- custom reports and saved views remain deterministic
- run/rules provenance remains first-class
- old chart-construction compatibility paths are removed or explicitly transferred to Phase 48 only for final deletion
- all export formats preserve semantic meaning

This phase closes functional completion of every user-facing workspace.

## 2. Current-state baseline

Reports 1.2.4 already has a strong foundation.

Current domain models include:

- ReportContext
- TitleBlock
- SubtitleBlock
- NarrativeBlock
- ProvenanceBlock
- KPIGroupBlock
- ChartBlock
- TableBlock
- SavedViewBlock
- DividerBlock
- PageBreakBlock
- ReportDefinition
- ReportWarning
- ReportKpiItem
- RenderedTextBlock
- RenderedProvenanceBlock
- RenderedKPIGroupBlock
- RenderedChartBlock
- RenderedTableBlock
- RenderedStructuralBlock
- RenderedBrokenBlock
- ReportResult

Current runtime strengths:

- ReportContext pins PFETL run
- Core version/schema/settings/rules snapshot IDs preserved
- deterministic block execution
- required vs optional block behavior
- custom definitions
- saved views
- report run history
- PDF/XLSX/PPTX/CSV/PNG/SVG export
- editable PowerPoint support for simple charts/tables
- provenance comparison on rerun

## 3. Current architectural debt

Important current issues:

- report registry builds some Plotly figure dictionaries directly
- report templates/registry depend on legacy UI chart/theme helpers
- RenderedChartBlock carries raw figure_dict
- exporter APIs accept dict[str, Any] Plotly payloads
- exporter modules contain high Any/suppression counts due third-party libraries
- reports can drift from redesigned page analytics unless registry sources are migrated
- current report source IDs may map to old chart semantics after domain redesign
- report pages duplicate some analytical component presentation patterns

## 4. Target reports architecture

~~~text
reports/
├── __init__.py
├── models/
│   ├── context.py
│   ├── definitions.py
│   ├── blocks.py
│   └── results.py
├── registry/
│   ├── core.py
│   ├── sources.py
│   └── builtin.py
├── runtime/
│   ├── context.py
│   ├── resolver.py
│   └── service.py
├── editor/
│   ├── models.py
│   ├── validation.py
│   └── service.py
├── templates/
│   ├── overview.py
│   ├── household.py
│   ├── wealth.py
│   ├── investments.py
│   ├── tax.py
│   ├── fire.py
│   ├── operations.py
│   └── evidence.py
└── exporters/
    ├── common.py
    ├── pdf.py
    ├── xlsx.py
    ├── pptx.py
    ├── csv.py
    └── image.py
~~~

This tree is conceptual. Avoid micro-files where an existing cohesive module is already appropriately sized.

## 5. Presentation structure

~~~text
presentation/pages/reports/
├── __init__.py
├── page.py
├── catalog.py
├── preview.py
├── editor.py
├── history.py
└── dialogs.py
~~~

## 6. Report authority model

Reports are a consumption layer.

They may:

- select analytical snapshots
- select visualization contracts
- format narrative/provenance
- compose blocks
- export rendered results

Reports must not:

- calculate net worth
- calculate XIRR
- calculate tax
- reconstruct FIRE
- build alternative allocation semantics
- query arbitrary Gold tables when a domain service owns the analytical question
- create report-only business logic

## 7. ReportContext contract

Preserve and strengthen:

- profile ID
- PFETL run ID
- Core version
- schema version
- settings snapshot ID
- rules snapshot ID
- resolved PeriodContext
- FilterSet
- Studio version
- generated timestamp
- currency mode

Add only fields needed for deterministic replay.

ReportContext remains immutable.

## 8. Run-pinned reproducibility

A report rerun against an explicitly selected historical run must:

- resolve that PFETL run
- resolve its period/filter context
- resolve its settings/rules provenance
- never silently substitute current run data
- emit provenance changes when rerunning a saved report under a different run

## 9. Report block contract

Retain block categories:

- title
- subtitle
- narrative
- provenance
- KPI group
- chart
- table
- saved view
- divider
- page break

The block definition stores references/configuration, never materialized analytical data.

## 10. Rendered chart contract migration

Replace raw figure_dict as the public report chart contract.

Preferred:

~~~text
RenderedChartBlock
  -> visual_id
  -> FigureSpec / typed rendered figure contract
  -> title
  -> source metadata
  -> methodology metadata
~~~

Exporter-specific serialization converts FigureSpec through the Phase-13 Plotly adapter.

No report registry source manually creates raw Plotly dictionaries after migration.

## 11. Rendered KPI contract

Report KPI items should reuse the same semantic presentation information as interactive KPI components:

- stable KPI ID where available
- label
- value
- format
- formatted value
- comparison
- tone/status
- breakups
- source
- methodology
- completeness

Do not reduce a rich incomplete Tax KPI to a plain formatted number.

## 12. Rendered table contract

A table block contains:

- typed column definitions
- bounded TabularRows / domain rows converted to exporter-neutral cells
- source metadata
- row-limit state
- optional drill/evidence metadata omitted from static output when not meaningful

No raw arbitrary Python objects.

## 13. Report source registry

Every report source must have:

- stable source ID
- source kind
- owning domain
- required analytics service/snapshot
- optional FigureSpec builder
- supported periods
- supported filters
- source surfaces
- output contract
- deprecation/supersession metadata

## 14. Source-ID compatibility matrix

Before migration, create a complete inventory of every registered report source ID.

Examples already present include:

- overview.kpis
- overview.net_worth_trend
- portfolio.kpis
- performance.xirr_vs_benchmark_chart
- tax_pos.kpis
- fire.kpis
- ops.health_kpis
- forensic.kpis
- evidence.kpis
- tax_inv.kpis

Each source ID is classified:

- retained unchanged
- retained but points to new domain contract
- superseded with compatibility alias
- removed with template migration

No source silently changes meaning under the same ID.

## 15. Compatibility alias rule

A compatibility alias may exist only when:

- old and new analytical meaning are equivalent
- source ID stability is needed for saved custom reports
- the alias has a documented final removal policy

If semantics changed materially, use a new source ID and migrate definitions explicitly.

## 16. Built-in report inventory

Preserve all current built-in reports, including the existing portfolio of approximately 15 templates across:

- executive/monthly/FY
- income
- expense
- cashflow
- wealth
- portfolio
- performance/benchmark
- investment tax
- tax position
- FIRE
- operations
- forensic
- evidence
- currency/other current built-ins

The implementation must enumerate the exact 1.2.4 registry and map every definition.

## 17. Built-in template modernization

Every built-in template must use redesigned domain sources from Phases 19-46.

Examples:

- Tax Position report uses Phase-40/41 contracts
- FIRE report uses Phase-43/44 contracts
- Portfolio report uses Phase-33/35 contracts
- Performance report uses Phase-34 contracts
- Investment Tax report uses Phase-36/37 contracts
- Operations report uses Phase-45 contracts

No template imports legacy chart builders directly.

## 18. Overview and Household reports

Where existing templates use Overview/Household sources, update them to:

- redesigned KPI IDs
- redesigned FigureSpec IDs
- preserved stable source IDs where meaning is unchanged

Information-preservation mapping from domain phases is authoritative.

## 19. Custom report editor

The editor supports:

- create
- rename
- clone
- delete
- reorder blocks
- configure period/filter overrides
- choose registered KPI/chart/table sources
- add narrative
- add provenance
- add saved view
- page breaks/dividers

It must not expose arbitrary Python or raw SQL blocks.

SQL results may be included only through a validated Saved View contract if current product scope supports it.

## 20. Editor validation

Validate before save/run:

- unique block IDs
- registered source IDs
- compatible source kind
- required field presence
- period/filter validity
- saved-view existence/compatibility
- no duplicate required provenance if policy forbids it
- report name/id constraints

Broken saved definitions should load in a recoverable degraded state where possible.

## 21. Required vs optional blocks

Required block failure:

- report run fails with RequiredReportBlockError
- user gets actionable failure

Optional block failure:

- report completes with RenderedBrokenBlock / ReportWarning
- export visibly marks omitted/broken analytical content

Do not silently omit failed blocks.

## 22. Report catalog

Catalog cards show:

- report name
- description
- built-in/custom
- default period
- block count/types
- relevant domains
- last run if available
- supported exports

## 23. Report preview

Preview uses shared analytical components where feasible.

The preview should visually resemble exported semantic hierarchy but does not need pixel parity.

It must preserve:

- KPI completeness
- chart title/source
- table headings
- provenance
- warning blocks

## 24. Report history

History table includes:

- report definition
- run timestamp
- PFETL run
- period
- filters summary
- export format where recorded
- success/failure/warnings
- provenance comparison action where applicable

Persist through Phase-09 ReportRunsRepository.

## 25. Exporter-neutral pipeline

Authoritative pipeline:

~~~text
ReportDefinition
  -> ReportService
  -> ReportResult / RenderedBlocks
  -> Export adapter
  -> PDF / PPTX / XLSX / CSV / PNG / SVG
~~~

No exporter queries analytics.

No exporter mutates ReportResult.

## 26. PDF exporter

PDF must support:

- title/narrative
- provenance
- KPI groups
- charts
- tables
- page breaks
- warnings/broken blocks

Chart images use the shared Plotly adapter + static image renderer.

Font fallback remains internal and must preserve INR/Unicode where possible.

Do not expose or ship font files.

## 27. PowerPoint exporter

Preserve editable 16:9 output.

Policy:

- simple single-axis line/bar charts may become native editable PowerPoint charts
- complex visuals remain high-DPI images
- KPI/text/table shapes remain editable
- provenance footer remains editable

The exporter must not reinterpret chart data.

## 28. Native chart eligibility

Create an explicit FigureSpec-to-PPT capability check.

Native conversion allowed only when:

- trace families supported
- single compatible axis
- category alignment valid
- no unsupported annotations/secondary axis
- semantic formatting can be preserved

Otherwise image fallback is mandatory.

## 29. XLSX exporter

Workbook structure should preserve:

- report metadata/provenance sheet
- KPI sections
- tables as structured sheets
- chart source data where current behavior supports it
- warnings

Sheet names sanitized and unique.

Numeric values remain numeric where possible, not formatted strings only.

## 30. CSV exporter

CSV is meaningful for table blocks / saved-view tabular outputs.

For a multi-block report:

- either export a selected table block
- or produce a clearly defined bundle if the current architecture supports it

Do not flatten unrelated KPI/chart/table blocks into one malformed CSV.

## 31. PNG / SVG exporter

Image export applies to a selected FigureSpec/chart block.

Use the same static renderer used by reports.

No alternate chart construction.

## 32. Export parity contract

For a representative FigureSpec verify across:

- interactive Plotly
- PDF image
- PPTX native/image fallback
- PNG
- SVG

Semantic parity includes:

- series
- trace count
- labels
- legend
- axes
- value formatting
- null gaps
- target/benchmark references

Pixel parity is not required.

## 33. Completeness and disclaimers

Tax/investment-tax reports preserve:

- indicative status
- estimate completeness
- missing counts
- run/rules provenance

FIRE reports preserve:

- simulation ID/provenance
- percentile labels
- assumption context

Do not export a cleaner but less truthful version than the interactive page.

## 34. Saved View blocks

Saved View report blocks replay the validated Saved View under the ReportContext.

If incompatible:

- optional block -> warning/broken block
- required block -> report failure

Do not silently rewrite the Saved View.

## 35. Export file safety

Continue:

- filename sanitization
- safe output path preparation
- sheet-name sanitization
- bounded temporary files
- no user-secret leakage in filenames/metadata

## 36. Third-party typing boundary

Unavoidable dynamic typing from:

- Plotly
- ReportLab
- python-pptx
- xlsxwriter

is isolated inside exporter adapters.

Category A/B suppressions are allowed only with explicit reason.

No report business model or registry source may use Any merely because exporters are dynamic.

## 37. Performance

Report execution uses shared domain service/cache semantics.

Rules:

- same source requested multiple times in one report should reuse the same snapshot/cache
- chart rendering happens after analytics resolution
- static image rendering is not repeated for the same chart/format unnecessarily in one export
- large tables remain bounded by block max_rows
- export does not materialize unrelated report blocks

## 38. Report regression fixtures

Create deterministic fixture reports for:

1. Executive/Overview
2. Household
3. Wealth
4. Investments
5. Tax
6. FIRE
7. Operations/Evidence
8. Custom mixed report

For each fixture retain expected:

- block IDs/order
- source IDs
- KPI values
- table shape
- figure IDs
- warnings
- provenance

## 39. Export smoke matrix

Required smoke coverage:

| Report fixture | PDF | PPTX | XLSX |
|---|---|---|---|
| Executive | required | required | required |
| Investments | required | required | required |
| Tax | required | required | required |
| FIRE | required | required | required |
| Operations/Evidence | required | required | required |

Also test:

- CSV for representative table
- PNG and SVG for representative simple and complex charts

## 40. Legacy import audit

Before Gate C:

- search all reports/templates for imports from old ui/charts modules
- search for raw Plotly dict construction in registry/templates
- search for direct analytics SQL/query functions
- search for compatibility shims from Phases 19-46
- map every surviving legacy import

Target:

- no legacy chart builder imports
- no manual report-only Plotly construction
- no report-only financial formulas

## 41. Information preservation

Every current built-in template and source must map to the redesigned domain architecture.

Create:

- built-in report mapping
- source-ID mapping
- chart mapping
- KPI mapping
- table mapping
- export behavior mapping

No report is dropped merely because its original source was refactored.

## 42. Responsive reports page

Wide:

- catalog cards in responsive grid
- preview/editor may use split layout
- history table full width

Narrow:

- catalog cards stack
- editor/preview stack
- large tables scroll
- export controls remain reachable
- provenance/warnings remain visible

Static exported page sizes are exporter-specific and not responsive.

## 43. Testing

Cover:

- ReportContext resolution
- historical run resolution
- provenance comparison
- source registry uniqueness
- source alias migration
- block validation
- required/optional failure
- saved-view replay
- custom report CRUD
- report history
- static export capability failure
- filename/sheet sanitization
- PDF/PPTX/XLSX/CSV/PNG/SVG
- FigureSpec serialization
- native PPT eligibility/fallback
- incomplete Tax export
- FIRE uncertainty export

## 44. Gate C requirements

Phase 47 closes the Functional Completion Gate.

Before Gate C passes:

- Tax complete through Phase 42
- FIRE complete through Phase 44
- Operations complete through Phase 45
- Explorer complete through Phase 46
- Reports and exports fully migrated
- Overview/Household/Wealth/Investments reports aligned to redesigned domains
- all current built-in reports mapped
- no report-only financial methodology
- no legacy chart-construction architecture
- all user-facing routes are on Studio 2.0 architecture
- query/performance budgets exist
- visual regression exists
- export smoke matrix passes
- compatibility shims have removal status

## 45. Gate C audit report

Create a Gate C report containing:

- route/workspace completion matrix
- report/template completion matrix
- report source-ID migration map
- legacy import/shim audit
- typing-debt trend
- architecture audit
- visual-regression status
- query/performance status
- export smoke results
- known Phase-48 cleanup items

## 46. Acceptance criteria

- [ ] Reports architecture decomposed cleanly
- [ ] ReportContext remains deterministic/run-pinned
- [ ] RenderedChartBlock uses typed FigureSpec contract
- [ ] report registry uses redesigned domain services
- [ ] no report-only financial calculations
- [ ] all built-in reports mapped and functional
- [ ] custom report editor preserved/upgraded
- [ ] saved-view blocks validated
- [ ] report history uses Phase-09 persistence
- [ ] PDF exporter migrated
- [ ] PPTX exporter migrated with explicit native/fallback policy
- [ ] XLSX exporter migrated
- [ ] CSV semantics clarified
- [ ] PNG/SVG use shared renderer
- [ ] semantic export parity tests pass
- [ ] Tax/FIRE completeness/provenance preserved in exports
- [ ] legacy report chart imports removed
- [ ] dynamic third-party typing isolated
- [ ] report performance budget passes
- [ ] Gate C audit report produced
- [ ] Gate C formally passes
- [ ] full quality gate passes

## 47. Completion evidence

Provide:

- before/after Reports tree
- built-in report inventory/migration matrix
- source-ID compatibility matrix
- FigureSpec report integration proof
- export parity samples
- PDF/PPTX/XLSX representative outputs
- CSV/PNG/SVG smoke results
- legacy import audit
- query/cache reuse report
- Gate C audit report

## 48. Non-goals

Do not create a second reporting data model independent of Studio analytics.

Reports are deterministic consumers of the same financial intelligence contracts used by the interactive workbench.
