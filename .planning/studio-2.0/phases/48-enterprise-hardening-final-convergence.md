# Phase 48 - Enterprise Hardening & Final Convergence

Status: **Implementation specification**
Estimated implementation effort: **XL | 4-6 focused engineering days (FED)**
Batch: **6 - Final convergence and certification**
Depends on: **Phase 47; Gate C passed**
Gate: **Enterprise Certification Gate (Gate D)**
Change type: **programme-wide hardening, cleanup, certification and release-readiness**
Primary scope: **entire Studio 2.0 codebase, tests, documentation, reports, exporters and planning acceptance evidence**
Feature policy: **no new product capability unless required to close a documented defect in Phases 01-47**

## 1. Objective

Certify that PFETL Analytics Studio 2.0 is:

- architecturally coherent,
- strongly typed,
- behaviorally complete,
- analytically faithful,
- visually consistent,
- performant within explicit budgets,
- documented to PFETL Core standards,
- free of known structural debt introduced or exposed during migration,
- free of stale compatibility layers,
- ready to operate as the PFETL Financial Intelligence Workbench.

Phase 48 is not a dumping ground for unfinished features.

Every item in this phase is either:

1. verification of a contract established earlier,
2. removal of temporary migration debt,
3. hardening of cross-programme quality,
4. final certification evidence.

## 2. Certification principle

The implementation programme follows:

~~~text
Phases 01-18  -> Build the machine
Phases 19-47  -> Migrate and enrich every user-facing capability
Phase 48      -> Prove the machine
~~~

A Phase-48 failure must be traced back to the owning earlier phase or resolved as hardening.

Do not silently weaken an earlier contract to make certification pass.

## 3. Required certification domains

Gate D covers all of:

1. Architecture
2. Dependency direction
3. Typing
4. Suppression debt
5. Code structure
6. Documentation
7. Analytical fidelity
8. Information preservation
9. KPI/visual contract integrity
10. Null/completeness semantics
11. Query/performance budgets
12. Visual regression
13. Responsive behavior
14. Interaction/drill integrity
15. Report/export parity
16. Persistence/state compatibility
17. Security/read-only guarantees
18. Compatibility shim removal
19. Dead code/import cleanup
20. Programme acceptance evidence

## 4. Final package architecture audit

Compare the implemented tree against the Phase-02 target architecture and all later bounded refinements.

The audit must classify each package/module as:

- expected,
- explicitly approved extension,
- compatibility shim,
- legacy debt,
- dead/unowned.

No module may remain "because it was there before" without ownership.

## 5. Architecture dependency rules

Enforce import constraints such as:

~~~text
data
  must not import analytics/presentation

semantic
  must not import data readers or presentation

analytics
  may import data + semantic + shared contracts
  must not import NiceGUI/presentation

visualization
  may import typed analytical/view contracts
  must not import DB readers or NiceGUI

presentation
  may import analytics + visualization + application state
  must not contain raw SQL

reports
  consume analytics + visualization contracts
  must not create financial methodology

exporters
  consume rendered report/figure contracts
  must not query data
~~~

Add/import architecture tests where not already present.

## 6. Architecture test suite

Required automated checks include:

- analytics cannot import NiceGUI,
- data cannot import presentation,
- semantic cannot import presentation/data readers,
- visualization primitives cannot import NiceGUI,
- pages cannot import DuckDBReader/ControlPlaneReader directly,
- report templates cannot import legacy UI chart modules,
- exporters cannot import analytics queries,
- no circular domain dependency across Wealth/Investments/Tax/FIRE.

The suite should fail with actionable module paths.

## 7. Final typing policy audit

Re-run the Phase-04 policy against the whole repository.

Targets:

### Semantic

- Any = 0
- type ignores = 0
- Pyright ignores = 0

### Analytics models/services

- Any = 0 except explicitly approved raw JSON/dynamic Explorer boundary types
- internal type ignores = 0

### Visualization contracts

- Any = 0

### Presentation

- Any approximately 0
- framework callback escape hatches localized

### Reports business models/runtime

- Any approximately 0

### Third-party adapters

Controlled exceptions only for:

- NiceGUI typing gaps
- Plotly typing gaps
- pystray
- ReportLab
- python-pptx
- xlsxwriter

Every remaining exception must be classified and justified.

## 8. Typing-debt inventory

Generate a machine-readable inventory of:

- Any
- dict[str, Any]
- Sequence[Any]
- cast
- type: ignore
- pyright: ignore
- pylint: disable
- noqa

Each occurrence records:

- file,
- line,
- category,
- reason,
- owner,
- allowed/forbidden,
- removal status.

No unexplained suppression survives Gate D.

## 9. Suppression classification

Use categories:

### Category A - external typing limitation

Allowed with localized justification.

### Category B - framework/library stub mismatch

Allowed only when wrapper/protocol cannot reasonably remove it.

### Category C - internal architecture/type mismatch

Must be zero at Gate D.

Examples of prohibited Category C:

- page passing wrong DTO and ignoring arg-type,
- disabling too-many-statements instead of decomposition,
- broad cast replacing missing validation,
- suppressing duplicate-code instead of deliberate abstraction decision.

## 10. Structural lint debt

Resolve structural Pylint suppressions introduced for:

- too-many-lines,
- too-many-statements,
- too-many-branches,
- duplicate-code where meaningful.

Do not chase arbitrary numeric perfection.

If a cohesive module remains above a configured threshold, document why its cohesion is stronger than further splitting.

No module-level structural suppression remains merely because refactoring was deferred.

## 11. Dead code audit

Detect and remove:

- unused compatibility helpers,
- unused chart builders,
- unused old page modules,
- unused DTOs,
- unused report source aliases,
- stale exports in __init__.py,
- unreachable branches,
- deprecated adapters with no consumer.

Removal must be covered by tests or repository search evidence.

## 12. Barrel export audit

Review large __init__.py barrels.

Rules:

- domain packages expose curated public APIs,
- internal implementation classes/functions stay internal,
- avoid re-exporting every model/query/helper,
- eliminate circular imports caused by barrels.

Produce before/after export counts for major barrels.

## 13. Compatibility shim audit

Inventory every shim introduced during Phases 19-47.

Each shim must be:

- removed,
- retained with explicit external compatibility reason,
- moved to a clearly marked compatibility module with removal policy.

Internal migration shims with no external consumer must be removed before Gate D.

## 14. Legacy chart architecture audit

Repository-wide search must prove:

- no domain page imports legacy ui/charts_* implementation modules,
- no report source manually builds old Plotly dictionaries,
- no duplicated chart-construction path exists outside the typed visualization architecture,
- static export uses the shared FigureSpec/Plotly adapter.

Any surviving old module must have zero production consumers or be removed.

## 15. KPI ID integrity

Collect every stable KPI ID across all domains.

Validate:

- global uniqueness,
- stable naming convention,
- owning domain,
- source metric,
- format,
- comparison semantics,
- tooltip/methodology reference,
- report usage where applicable.

Duplicate IDs are Gate-D blockers.

## 16. Visual ID integrity

Collect every stable visual ID.

Validate:

- global uniqueness,
- owning domain,
- analytical question,
- source snapshot,
- FigureSpec builder,
- interaction contract,
- report usage,
- visual-regression fixture.

Duplicate IDs or orphan visual specs are Gate-D blockers.

## 17. Analytical question inventory

Create a final inventory:

~~~text
Domain
 -> analytical question
 -> KPI / visual / table
 -> source
 -> drill
 -> report usage
~~~

Required domains:

- Overview
- Household Income
- Household Expense
- Household Budget
- Household Cashflow
- Transactions & Evidence
- Wealth
- Investments
- Tax
- FIRE
- Operations
- Explorer

This proves coverage at the question level rather than only file level.

## 18. Information-preservation audit

Combine all phase preservation matrices.

For every meaningful 1.2.4 KPI/chart/table/drill:

- retained,
- improved,
- merged,
- superseded,
- intentionally removed.

If intentionally removed:

- rationale required,
- replacement question required when applicable,
- no information loss without explicit programme approval.

Produce a repository-wide preservation summary.

## 19. Null / unknown / incomplete audit

Review all financial/operational presentation paths for:

- null shown as zero,
- missing benchmark shown as 0,
- missing tax estimate shown as 0,
- missing FX shown as 0,
- incomplete totals shown as complete,
- unknown category forced into base/default category,
- missing evidence connected visually as continuous data.

Add tests for each critical class of null semantics.

## 20. Completeness-state standard

Use consistent states where applicable:

- complete,
- partial,
- unavailable,
- empty,
- not applicable,
- locked/no-run where system state differs.

Do not invent domain-specific synonyms when a shared state exists.

## 21. Financial methodology audit

Prove Studio does not own/recalculate Core truth for:

- net worth,
- savings-flow semantics,
- XIRR,
- benchmark methodology,
- FX attribution,
- FIFO,
- lot depletion,
- tax rates/classification,
- tax liability methodology,
- FIRE simulation,
- inflation methodology,
- realized reconstruction.

Transparent presentation derivations remain documented.

## 22. Query budget certification

Every major route must have an explicit initial-load budget and lazy-load budget.

Required routes:

- Overview
- Household
- Wealth
- Investments
- Tax
- FIRE
- Operations
- Explorer
- Reports

Measure:

- query count,
- repeated query fingerprints,
- cache hits/misses,
- initial render time,
- heavy-tab activation cost.

Do not certify only synthetic empty fixtures.

Use representative realistic fixtures.

## 23. Performance regression thresholds

Define allowed regressions relative to the Phase-18/route baselines.

At minimum:

- no N+1 query patterns,
- no one-query-per-chart behavior,
- no full-history load for every asset/holding,
- no full event/payload/evidence materialization on initial route load,
- bounded tables,
- lazy heavy tabs.

If a route exceeds budget, optimize before Gate D.

## 24. Memory and payload discipline

Review:

- cache entry sizes,
- large table snapshots,
- payload/evidence loading,
- exported image bytes,
- report rendering memory,
- browser-side Plotly payload size where measurable.

Do not keep large raw payloads in long-lived app state.

## 25. Visual regression programme

Create/complete visual regression baselines for representative states of every major workspace.

Required states include:

- normal/ready,
- empty,
- partial/incomplete where applicable,
- narrow layout,
- key filter active,
- one deep drill/detail surface.

Coverage must include advanced visuals:

- Sankey,
- waterfall,
- treemap/sunburst,
- heatmap,
- scatter/quadrant,
- maturity ladder,
- histogram,
- fan/range band,
- provenance/evidence markers.

## 26. Visual regression philosophy

Visual regression checks:

- hierarchy,
- presence,
- clipping,
- labels,
- legends,
- layout,
- semantic state rendering.

It does not require pixel-perfect anti-aliasing equality across platforms.

Use stable tolerances/masking for non-semantic rendering noise.

## 27. Responsive certification

Certify at agreed breakpoints for:

- wide desktop,
- standard laptop,
- narrow/mobile-width layout.

Validate:

- no clipped KPI values,
- no inaccessible filters,
- tables scroll rather than truncate critical columns,
- charts receive adequate height,
- Sankey/treemap/matrix labels remain usable,
- drawers/dialogs fit viewport,
- no analytical information is deleted solely for width.

## 28. Accessibility review

Validate:

- keyboard reachability for major controls,
- visible focus,
- semantic labels,
- color not sole carrier of positive/negative/status meaning,
- sufficient contrast,
- tooltip information not the sole location of critical facts,
- table headings remain readable.

Where Plotly accessibility is limited, provide surrounding text/table context for critical analytics.

## 29. Interaction integrity audit

For every interactive visual/drill:

- input event normalized through Phase-17 interaction layer,
- stable typed identifiers used,
- selected state visible,
- clear reset/back path,
- period/filter context preserved,
- target route valid,
- no raw framework payload leaks into analytics service.

Create automated tests for representative cross-domain drills.

## 30. Filter/period propagation audit

Verify:

- global period applies consistently,
- comparison period semantics preserved,
- local filters do not silently change global KPI scope,
- filtered/unfiltered scope labels appear where required,
- cross-route navigation carries only intended filter context,
- historical run viewing does not jump to latest data.

## 31. State persistence compatibility

Validate Phase-09 repositories for:

- profiles,
- preferences,
- saved views,
- report definitions,
- report runs/history.

Test migration/replay of existing 1.2.4 Studio state where compatibility is intended.

Invalid or obsolete persisted objects must degrade safely with explicit status.

## 32. Catalog/compatibility audit

Validate Phase-06 behavior against representative PFETL schemas:

- expected surfaces,
- missing required surfaces,
- additive new columns,
- unexpected new surfaces,
- locked warehouse,
- Control Plane still available,
- drift status.

Studio must not fail merely because an additive column appears.

## 33. Read-only/security certification

Prove:

- DuckDB opens read-only,
- Explorer SQL blocks writes/DDL/unsafe actions,
- no page mutates Core/Control Plane,
- Operations contains no retry/repair action,
- report/export output paths are sanitized,
- operational payload/export handling avoids secret leakage,
- local paths are sanitized where exported.

## 34. Report source certification

For every registered report source:

- ID unique,
- owner known,
- analytics service current,
- FigureSpec current,
- period/filter support documented,
- compatibility alias status known.

No source may import a removed/legacy implementation module.

## 35. Built-in report certification

Run every built-in report.

For each verify:

- all required blocks resolve,
- KPI values match owning domain snapshot,
- figures match owning visual contract,
- tables match owning domain data,
- provenance correct,
- warnings truthful,
- no deprecated source IDs unless intentionally aliased.

## 36. Export parity certification

Required formats:

- PDF,
- PPTX,
- XLSX,
- CSV,
- PNG,
- SVG.

Representative complex visual exports must preserve:

- labels,
- series,
- legend,
- units,
- target/benchmark lines,
- null gaps,
- completeness/provenance where relevant.

## 37. PowerPoint certification

Validate:

- native editable charts only for eligible simple figures,
- complex charts fall back to high-quality images,
- editable text/tables,
- provenance footer,
- correct numeric format,
- no semantic changes during native conversion.

## 38. Excel certification

Validate:

- numeric cells remain numeric,
- sheet names safe/unique,
- provenance sheet present,
- missing values remain blank/NA according to contract rather than zero,
- large tables respect row limits/export rules.

## 39. PDF certification

Validate:

- Unicode/INR support or documented fallback,
- chart resolution,
- page breaks,
- headers/footers,
- no clipped tables,
- disclaimers/provenance present where required.

## 40. Static image certification

PNG/SVG export must use the shared visualization renderer.

Test:

- simple line/bar,
- waterfall,
- Sankey,
- treemap/sunburst,
- heatmap,
- scatter,
- fan band.

Fallback/unsupported behavior must be explicit.

## 41. Documentation audit

Fix and run the Studio documentation auditor against the correct source package.

Audit:

- public API docstrings,
- package/module Owns / Does not own blocks,
- missing documentation,
- stale module references,
- README package examples,
- phase acceptance evidence links where maintained.

No incorrect personal-finance-etl source root remains.

## 42. API docstring standard

Public APIs use NumPy-style docstrings.

Architecture-significant packages/modules include:

~~~text
Owns
----
...

Does not own
-------------
...
~~~

No competing Google-style standard.

## 43. Comment quality audit

Comments should explain:

- why,
- invariants,
- external limitations,
- non-obvious business semantics.

Remove comments that merely narrate obvious code.

## 44. Test-suite structure

Reorganize tests where necessary so ownership mirrors production architecture.

Expected broad structure:

~~~text
tests/
├── architecture/
├── typing_policy/
├── data/
├── semantic/
├── analytics/
│   ├── overview/
│   ├── household/
│   ├── wealth/
│   ├── investments/
│   ├── tax/
│   ├── fire/
│   ├── operations/
│   └── explorer/
├── visualization/
├── presentation/
├── reports/
└── integration/
~~~

Do not move tests purely for aesthetics if ownership is already clear.

## 45. Analytical invariant suite

Required invariant families include:

- net-worth attribution reconciliation,
- cashflow reconciliation,
- budget variance,
- allocation weights,
- benchmark null semantics,
- lot tax completeness,
- realized/reconciliation identities where defined,
- Tax bridge/reconciliation,
- FIRE percentile ordering,
- source/operation diff invariants,
- report-source parity.

## 46. Integration test suite

End-to-end route/service tests should cover representative:

- ready profile/run,
- locked warehouse,
- no run,
- partial compatibility,
- historical run,
- incomplete Tax,
- missing benchmark/FX,
- simulation unavailable,
- Explorer saved-view replay,
- report rerun/export.

## 47. Quality gate certification

Gate D requires successful execution of the repository's full quality toolchain, including the configured equivalents of:

- Ruff lint,
- Ruff format check,
- Mypy,
- Pyright,
- Pylint,
- Pytest,
- documentation audit,
- architecture tests,
- typing-debt audit,
- visual regression,
- performance/query-budget checks,
- report/export smoke tests.

Do not claim certification from configuration inspection alone.

## 48. Quality-gate failure policy

A failed quality gate is not waived merely because the underlying feature works.

Allowed waivers:

- external tool/library defect,
- environment-specific rendering limitation,
- explicitly documented and approved exception.

Every waiver requires:

- owner,
- reason,
- affected scope,
- expiry/review condition.

## 49. Dependency audit

Review production dependencies for:

- unused packages,
- duplicate libraries,
- overly broad dependency groups,
- stale pins,
- typing-stub needs,
- optional export dependencies.

Do not upgrade versions solely for novelty during hardening.

Upgrade only to resolve:

- security,
- compatibility,
- typing,
- correctness,
- supported-runtime issues.

## 50. Python/runtime certification

Confirm compatibility with the programme's supported Python version and packaging metadata.

Validate:

- install,
- launch,
- route loading,
- optional exporter dependencies,
- development/test extras.

## 51. Naming audit

Apply the naming standards from the constitution:

- packages: nouns representing responsibility,
- services: responsibility-specific,
- DTOs/snapshots: precise analytical meaning,
- query functions: explicit data intent,
- visual IDs: stable domain prefix,
- KPI IDs: stable domain prefix.

Remove generic names such as helpers.py/utils.py when they hide unrelated responsibilities.

## 52. Duplicate logic audit

Search for repeated:

- KPI formatting,
- comparison formatting,
- section headers,
- loading/error/empty states,
- chart panel wiring,
- source/methodology captions,
- period/filter extraction,
- query state handling.

Abstract only when duplication represents one stable concept.

Do not introduce generic frameworks to eliminate tiny local repetition.

## 53. Error-handling audit

Review:

- broad Exception catches,
- swallowed errors,
- generic error messages,
- broken-block behavior,
- query exceptions,
- export failures,
- async task errors.

Top-level user-experience fault barriers may catch broad exceptions.

Internal services should catch narrow expected failures.

## 54. Logging and diagnostics

Ensure logs/diagnostics provide:

- route/domain,
- operation,
- run/profile identifiers where safe,
- failure class,
- actionable context.

Do not log:

- secrets,
- full sensitive payloads,
- credentials.

## 55. Release migration notes

Prepare implementation/release notes covering:

- major architecture changes,
- user-visible workspace changes,
- persisted-state compatibility,
- report source compatibility,
- removed/deprecated modules/APIs,
- known limitations.

This is engineering migration documentation, not marketing copy.

## 56. Gate A evidence review

Confirm Gate A evidence remains valid after later phases.

Recheck:

- architecture contracts,
- typing foundations,
- visualization architecture,
- component system,
- responsive design,
- interaction framework,
- query orchestration.

If later phases drifted from Gate A, fix the drift.

## 57. Gate B evidence review

Confirm:

- Overview,
- Household,
- Wealth,
- Investments

still satisfy:

- information preservation,
- query budgets,
- visual regression,
- architecture contracts,
- report integration.

## 58. Gate C evidence review

Confirm:

- Tax,
- FIRE,
- Operations,
- Explorer,
- Reports

satisfy Gate C.

Re-run report/export smoke tests after final cleanup.

## 59. Final programme acceptance matrix

Build one matrix:

| Phase | Objective satisfied | Acceptance checks | Evidence location | Open issue |
|---|---|---|---|---|

Rows:

- 01 through 48.

No phase may be marked complete with an undocumented open blocking issue.

## 60. Final architecture decision log

Record only material final decisions that differ from the original planning docs.

For each:

- decision,
- original expectation,
- final implementation,
- reason,
- affected phases.

Do not turn this into a second architecture manual.

## 61. Known limitations register

Create a concise register of true limitations that remain intentionally.

Each limitation includes:

- scope,
- user impact,
- workaround if any,
- why accepted,
- future trigger for reconsideration.

Do not list unfinished required work as a "known limitation".

## 62. Release-readiness checklist

Required:

- clean working tree for release candidate,
- version/package metadata updated,
- changelog/release notes prepared,
- migrations tested,
- quality gates green,
- Gate D report complete,
- no critical/high known defect,
- artifacts reproducible.

## 63. Gate D audit report

Create the final Enterprise Certification report containing:

1. Executive verdict
2. Architecture status
3. Typing/suppression status
4. Code-structure status
5. Documentation status
6. Analytical-preservation status
7. KPI/visual ID audit
8. Null/completeness audit
9. Query/performance results
10. Visual regression results
11. Responsive/accessibility results
12. Interaction/filter propagation results
13. Security/read-only results
14. Report/export results
15. Gate A/B/C revalidation
16. Remaining accepted limitations
17. Release-readiness verdict

## 64. Gate D severity model

Certification findings are categorized:

### Blocker

- financial correctness risk,
- write/security risk,
- broken architecture boundary affecting correctness,
- lost analytical capability,
- broken historical provenance,
- broken report/export truth.

### Major

- significant typing/structural debt,
- large performance regression,
- major visual/accessibility defect,
- unsupported stale compatibility layer.

### Minor

- non-critical documentation/style/visual polish.

Gate D requires:

- zero Blockers,
- zero unresolved Majors unless explicitly approved with release hold/waiver policy,
- Minors documented with owner.

## 65. Final acceptance criteria

- [ ] final package architecture audited
- [ ] architecture import tests pass
- [ ] Category C typing suppressions are zero
- [ ] typing-debt inventory complete
- [ ] structural lint debt resolved or explicitly justified
- [ ] dead code removed
- [ ] barrel exports curated
- [ ] internal compatibility shims removed
- [ ] legacy chart architecture removed
- [ ] KPI IDs globally unique
- [ ] visual IDs globally unique
- [ ] analytical question inventory complete
- [ ] information-preservation audit complete
- [ ] null/completeness audit passes
- [ ] Core methodology boundary verified
- [ ] query budgets pass for all major routes
- [ ] no N+1 query patterns remain
- [ ] memory/payload discipline reviewed
- [ ] visual regression suite passes
- [ ] responsive certification passes
- [ ] accessibility review passes agreed minimum bar
- [ ] interaction/drill audit passes
- [ ] filter/period propagation passes
- [ ] persisted state compatibility tested
- [ ] catalog compatibility/drift behavior tested
- [ ] read-only/security certification passes
- [ ] report source registry certified
- [ ] every built-in report runs
- [ ] PDF/PPTX/XLSX export smoke matrix passes
- [ ] CSV/PNG/SVG representative exports pass
- [ ] PowerPoint native/fallback policy tested
- [ ] documentation auditor uses correct Studio source root
- [ ] NumPy + Owns/Does not own documentation standard passes
- [ ] analytical invariant suite passes
- [ ] integration suite passes
- [ ] full configured quality gate passes
- [ ] dependency/runtime audit complete
- [ ] naming/duplicate/error-handling audits complete
- [ ] Gate A revalidated
- [ ] Gate B revalidated
- [ ] Gate C revalidated
- [ ] Phase 01-48 acceptance matrix complete
- [ ] final decision log complete
- [ ] known limitations register complete
- [ ] release-readiness checklist complete
- [ ] Gate D audit report produced
- [ ] zero Gate-D blockers remain
- [ ] Enterprise Certification Gate formally passes

## 66. Completion evidence

Provide:

- final package tree
- architecture import test report
- typing/suppression inventory
- dead-code/shim deletion report
- KPI/visual ID registry
- analytical question inventory
- information-preservation master matrix
- null/completeness audit results
- route query/performance report
- visual-regression report
- responsive/accessibility report
- interaction/filter propagation report
- state migration/compatibility report
- security/read-only report
- report source/built-in certification report
- export smoke/parity report
- documentation audit report
- quality-gate output
- Gate A/B/C revalidation
- Phase 01-48 acceptance matrix
- architecture decision log
- known limitations register
- release-readiness checklist
- Gate D Enterprise Certification report

## 67. Non-goals

Do not add a new analytical domain.

Do not redesign Core schemas.

Do not introduce speculative framework abstractions.

Do not weaken earlier acceptance criteria to obtain a green certification.

Phase 48 exists to make Studio 2.0 provably complete, coherent and maintainable.
