# PFETL Analytics Studio 2.0 Implementation Programme

Status: **Authoritative programme constitution**  
Baseline: **pfetl-analytics-studio 1.2.4**  
Core contract baseline: **personal-finance-etl 12.3.5**  
Target product identity: **PFETL Financial Intelligence Workbench**

## 1. Purpose

This programme transforms PFETL Analytics Studio from a feature-rich analytical companion into a maintainable, enterprise-grade financial intelligence workbench.

The programme is deliberately broader than a UI redesign. It must complete four transformations together:

1. **Software architecture**: decompose oversized modules, establish durable package boundaries, improve SRP/SOLID/DRY discipline, and make dependencies explicit and enforceable.
2. **Type and quality discipline**: replace checker appeasement with typed contracts, minimize `Any`, eliminate internal suppressions, strengthen documentation enforcement, and add architecture/performance/visual quality gates.
3. **Analytical depth**: preserve all useful current analytics while exploiting the full PFETL analytical substrate through richer metrics, comparisons, attribution, diagnostics, drill paths, evidence and provenance.
4. **UI/UX quality**: improve hierarchy, navigation, responsive layout, interaction, tooltips, visual grammar, loading/error/empty behaviour, accessibility and consistency without reducing analytical richness.

The programme is complete only when all four transformations converge.

## 2. Authoritative implementation rule

For any phase, the implementer should require only:

- this programme README,
- the phase document,
- the codebase at the phase starting point.

A phase document must therefore remove implementation ambiguity. It must specify architecture, affected modules, contracts, data sources, analytical semantics, visual behaviour, interactions, tests and acceptance criteria. It must not delegate design decisions through vague language such as "consider", "appropriate", "suitable", "could", or "add useful".

If a later phase must amend a shared foundation, that amendment must be explicit and justified. Shared contracts are otherwise treated as stable after their owning phase is completed.

## 3. Non-negotiable architecture invariants

### 3.1 Core remains authoritative

PFETL Core owns ingestion, reconciliation, FIFO/lot logic, financial methodology, tax logic, wealth/FIRE engines and authoritative analytical outputs.

Studio must not:

- import `personal_finance_etl`,
- recompute Core financial truth independently,
- mutate PFETL DuckDB,
- mutate the Control Plane,
- mutate Settings or FinancialRules,
- request Core schema churn merely to support presentation.

Studio may add Studio-owned semantic metadata, typed projections, derived presentation state, read-only query services and Studio-owned persistence.

### 3.2 Read-only data boundary

All PFETL external I/O remains behind typed data-access contracts. Pages and visualization modules must never open databases directly.

### 3.3 Dependency direction

The target dependency direction is:

```text
runtime / presentation
        ↓
application
        ↓
analytics
        ↓
semantic
        ↓
data
```

Visualization is a horizontal presentation-independent capability consumed by pages and reports:

```text
analytics DTOs
     ↓
visualization contracts
     ↓
Plotly adapters/builders
     ↓
presentation pages / reports / exporters
```

Forbidden dependency directions are enforced by architecture tests.

### 3.4 Thin pages

Page modules compose workspaces. They do not own raw SQL, financial calculations, domain aggregation semantics, generic Plotly construction, persistence, or reusable UI primitives.

### 3.5 Semantic authority

Metric meaning, legal aggregation, formatting semantics, dimensionality and additivity live in the semantic layer.

Pages do not invent aggregation semantics.

### 3.6 Information preservation

A redesign may retain, improve or explicitly supersede current analytics. It must not silently remove useful analytical capability.

For every removed/replaced KPI, chart or drill path, the implementing phase must document:

- prior analytical question,
- prior representation,
- replacement,
- information preserved,
- information added.

## 4. Engineering standards

> **Authoritative repository constitution:** [engineering-standards.md](engineering-standards.md) (established in Phase 01). All phases 02–48 must follow that document without inventing competing standards.

### 4.1 Design principles

Apply SOLID, SRP, DRY, KISS and YAGNI pragmatically.

The programme explicitly rejects abstraction theatre. Interfaces, protocols and indirection must exist because they protect a boundary, permit substitution, improve testability or express a reusable contract.

### 4.2 Typing policy

Type-checker success is not equivalent to sound typing.

The programme follows these rules:

- `Any` is a boundary-only escape hatch.
- Internal analytical contracts, semantic models, page view models and visualization contracts must be concretely typed.
- Prefer `object` when a value is unknown but must be narrowed.
- Prefer `Protocol` for structural consumption contracts.
- Prefer immutable dataclasses for lightweight internal DTOs.
- Prefer Pydantic models where validation or serialization boundaries justify them.
- Prefer `TypedDict` for stable dictionary-shaped external structures.
- Use `StrEnum`, aliases and `NewType` where closed sets or semantically distinct identifiers benefit from stronger typing.
- Raw database dictionaries must be converted to typed DTOs close to the query boundary.
- JSON-like data must use an explicit recursive JSON type rather than `dict[str, Any]`.
- `cast()` is permitted only where runtime validity is already guaranteed elsewhere.
- `# type: ignore`, `# pyright: ignore`, `# noqa` and Pylint disables may not be introduced to hide internal contract problems.

Suppressions are classified as:

1. **External typing limitation**: acceptable when a dependency lacks usable typing.
2. **Dynamic library boundary**: acceptable when localized to an adapter and justified.
3. **Internal architecture mismatch**: prohibited and must be fixed structurally.

### 4.3 Documentation policy

Studio must follow PFETL Core's documentation convention exactly:

- Public APIs use **NumPy-style docstrings**.
- Architectural package and significant module docstrings use the Core ownership block:
  ```text
  Owns
  ----
  - ...

  Does not own
  -------------
  - ...
  ```
- Every package `__init__.py` must include both `Owns` and `Does not own`.
- Architecture-significant modules should use the same ownership block when their boundary is not obvious from the package alone.
- Public classes/functions/methods require meaningful NumPy-style docstrings.
- Complex internal logic requires documentation when behaviour, financial meaning, null semantics, architectural constraints or non-obvious trade-offs are not evident from code.

This is deliberately aligned with PFETL Core's existing Ruff and documentation-auditor configuration.

Comments explain **why**, not syntax.

Production code, tests, and scripts under `src/`, `tests/`, and `scripts/` must remain free of programme vocabulary (`Phase XX`, `Studio 2.0`); docstrings and comments must describe domain/architectural semantics directly.

### 4.4 Naming

Packages and modules use lower snake case and domain-oriented names. Directories encode domain context so filenames remain short and stable.

Preferred module roles include:

- `models.py`
- `contracts.py`
- `queries.py`
- `service.py`
- `selectors.py`
- `repository.py`
- `adapters.py`
- `builders.py`

Avoid increasingly compound filenames that compensate for flat package structure.

### 4.5 Module-size guidance

Module size is a design signal, not a hard code-golf target:

- under 500 lines: normal,
- 500–900: inspect responsibility,
- 900–1,200: decomposition strongly considered,
- above 1,200: requires explicit architectural justification.

Structural Pylint suppressions such as `too-many-lines` or `too-many-statements` must be removed through decomposition where practical.

## 5. Analytical design philosophy

The target is:

> **maximum analytical richness, minimum analytical confusion**

Richness is controlled through hierarchy, grouping, progressive rendering, drill paths, compact comparison components, tooltips and consistent semantics, not by deleting useful information.

Every analytical workspace should deliberately address the following ladder where relevant:

1. **State**: what is true now?
2. **Change**: how is it changing?
3. **Composition**: what makes up the result?
4. **Comparison**: how does it compare with prior period, target, benchmark or rule?
5. **Attribution**: why did it move?
6. **Risk / exception**: what deserves attention?
7. **Detail**: which records caused it?
8. **Evidence / provenance**: can it be proven and which PFETL run/rules produced it?

Not every tab must render all eight layers, but each tab must have a declared analytical job.

## 6. Visualization grammar

Charts are selected by data structure and analytical question, not novelty.

Approved visualization families include:

- trend,
- comparison,
- composition,
- hierarchy,
- flow,
- attribution,
- distribution,
- relationship,
- risk/reward,
- uncertainty,
- temporal density,
- target/progress,
- bridge/reconciliation,
- lifecycle/maturity,
- provenance/lineage.

The approved visualization capability vocabulary includes lines, areas, bars, lollipops, dot plots, slopegraphs, bullets, gauges, waterfalls, Sankeys, sunbursts, treemaps, heatmaps, calendar heatmaps, scatter/bubble/quadrant views, fan bands, range charts, histograms, box/violin plots, Pareto views, maturity ladders and small multiples.

Uncommon charts are used only when they communicate the underlying structure better than a conventional alternative.

The visualization vocabulary is a **capability set, not a quota**. The programme must demonstrate genuine visual diversity, but it must not force every approved chart type into a workspace. A fan band belongs naturally to uncertainty/simulation work such as FIRE; a maturity ladder belongs to lot lifecycle analysis; a Sankey belongs to real flow/lineage structure. A dot plot, violin plot or slopegraph should remain unused when no analytical question is improved by it. Visual diversity is judged by fit between question, data structure and encoding, not by the number of distinct chart names used.

## 7. Tooltip and interaction philosophy

Tooltips are a second analytical layer, not decorative labels.

Where useful they include:

- raw value,
- share/contribution,
- comparison,
- target/benchmark,
- rank,
- delta,
- methodology/definition,
- completeness or uncertainty state,
- provenance context.

Drill and cross-filter behaviour must be deterministic and documented per visual.

## 8. Null and uncertainty semantics

Unknown, unavailable, incomplete and zero are distinct states.

Studio must preserve Core null/completeness semantics. It must not coerce unavailable XIRR, tax estimates, foreign-exposure ratios or similar values to zero merely for rendering convenience.

Visual and textual states must communicate:

- zero,
- unavailable,
- incomplete,
- not applicable,
- incompatible,
- locked,
- error.

## 9. UI/UX standards

The workbench must provide:

- consistent page hierarchy,
- coherent desktop-first responsive grids,
- compact but readable analytical density,
- semantic color roles,
- consistent typography and spacing,
- explicit loading/empty/error/locked states,
- predictable navigation and drill behaviour,
- readable tables,
- accessible contrast,
- visible interaction affordances,
- progressive loading for expensive content.

Richer pages must not become slower by default. Performance is part of UX.

## 10. Performance policy

Each major page/domain must have an explicit query/render strategy.

Preferred techniques:

- shared typed snapshots,
- query batching,
- avoiding repeated scans of the same mart,
- cache reuse using existing run/profile-aware cache semantics,
- lazy loading of inactive/deep tabs,
- progressive rendering,
- bounded table/drill payloads.

Performance regression tests and query budgets are introduced before programme completion.

## 11. Testing and quality gates

The target quality system includes:

- Ruff lint,
- Ruff format,
- Mypy strict,
- Pyright strict,
- Pylint,
- Pytest,
- documentation audit,
- architecture dependency tests,
- typing-debt audit,
- analytical invariant tests,
- UI/component smoke tests,
- visual regression/snapshot coverage for representative views,
- performance/query-budget checks,
- report/export regression coverage.

A green checker with broad `Any` or suppressions is not sufficient.

## 12. Target package architecture

The final tree is refined in Phase 02, but the programme direction is:

```text
pfetl_analytics_studio/
├── application/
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
│   ├── contracts/
│   ├── primitives/
│   └── domains/
├── presentation/
│   ├── shell/
│   ├── components/
│   ├── design_system/
│   └── pages/
├── reports/
├── persistence/
└── runtime/
```

The authoritative locked package tree, migration matrix, ownership table, and import boundaries are defined in [target-package-architecture.md](target-package-architecture.md) (locked in Phase 02).

## 13. Programme delivery model

The programme contains **48 phases** delivered in six batches.

### Batch 1: Engineering foundations, Phases 01–08
Architecture constitution, package architecture, quality gates, typed contracts, data boundary, catalog, semantic decomposition and application shell.

### Batch 2: Platform foundations, Phases 09–18
Persistence, analytics package pattern, presentation architecture, visualization contracts/adapters/primitives, analytical components, design system, interactions and query orchestration.

### Batch 3: Overview and Household, Phases 19–27
Overview cockpit plus Household Income, Expense, Budget, Cashflow and Transactions/Evidence.

### Batch 4: Wealth and Investments, Phases 28–38
Wealth attribution/allocation/risk and Investments allocation/performance/risk/lots/tax/realized/evidence.

### Batch 5: Specialist workbenches, Phases 39–47
Tax, FIRE, Operations, Explorer, Reports and export unification.

### Batch 6: Final certification, Phase 48
Repository-wide hardening and convergence.

### 13.1 Implementation effort model

Implementation effort is planned in **focused engineering days (FED)**.

One FED means approximately **5-6 hours of concentrated implementation work** by one experienced developer working AI-assisted against the current Studio codebase.

A phase estimate includes:

- implementation/refactoring,
- unit and integration tests required by that phase,
- typing/lint cleanup in touched code,
- required docstrings/module documentation,
- phase-specific acceptance evidence,
- normal debugging and review.

A phase estimate excludes:

- material PFETL Core contract/schema changes,
- newly discovered product scope,
- major third-party framework defects,
- unrelated repository cleanup,
- waiting/calendar overhead.

The ranges are planning envelopes, not deadlines. When implementation evidence materially changes the expected effort, update the phase estimate with the evidence and record the downstream programme impact.

Effort bands are relative complexity indicators:

| Band | Meaning |
|---|---|
| S | Localized contract/governance change with limited production-code movement |
| M | Bounded subsystem or structural refactor with normal test migration |
| L | Multi-module analytical/UX migration with substantial visualization and regression work |
| XL | Broad workbench, evidence/export integration, or programme-wide certification |

### Programme effort envelope

| Delivery segment | Phases | Base estimate |
|---|---:|---:|
| Foundation I | 01-08 | 10.5-17.5 FED |
| Foundation II | 09-18 | 15.5-25 FED |
| Overview + Household | 19-27 | 19.5-28.5 FED |
| Wealth + Investments | 28-38 | 28-42.5 FED |
| Specialist Workbenches | 39-47 | 25.5-38 FED |
| Enterprise Certification | 48 | 4-6 FED |
| **Total base programme** | **01-48** | **103-157.5 FED** |

For programme scheduling rather than phase execution, retain a **20-30% contingency reserve** for implementation discoveries. That produces a practical programme envelope of roughly **124-205 FED**.

The contingency is not automatically consumed. It exists for evidence-driven deviations, framework friction, migration surprises and cross-domain regression work.

### Phase effort index

| Phase | Effort | Phase | Effort |
|---:|---:|---:|---:|
| 01 | S · 0.5-1 FED | 25 | M · 2-3 FED |
| 02 | S · 1-1.5 FED | 26 | L · 2.5-3.5 FED |
| 03 | M · 1.5-2.5 FED | 27 | L · 2.5-3.5 FED |
| 04 | M · 1.5-2.5 FED | 28 | M · 1.5-2.5 FED |
| 05 | M · 1.5-2.5 FED | 29 | L · 2.5-3.5 FED |
| 06 | M · 1.5-2.5 FED | 30 | L · 2.5-3.5 FED |
| 07 | M · 1.5-2.5 FED | 31 | L · 2.5-3.5 FED |
| 08 | M · 1.5-2.5 FED | 32 | L · 2.5-4 FED |
| 09 | M · 1.5-2.5 FED | 33 | L · 2.5-4 FED |
| 10 | M · 1.5-2 FED | 34 | L · 2.5-4 FED |
| 11 | M · 1.5-2.5 FED | 35 | L · 2.5-4 FED |
| 12 | M · 1.5-2.5 FED | 36 | L · 3-4.5 FED |
| 13 | M · 1-2 FED | 37 | L · 2.5-4 FED |
| 14 | M · 1.5-2.5 FED | 38 | XL · 3.5-5 FED |
| 15 | M · 1.5-2.5 FED | 39 | M · 2-3 FED |
| 16 | M · 2-3 FED | 40 | L · 2.5-3.5 FED |
| 17 | M · 1.5-2.5 FED | 41 | M · 2-3 FED |
| 18 | M · 2-3 FED | 42 | L · 2.5-3.5 FED |
| 19 | M · 1.5-2.5 FED | 43 | L · 2.5-4 FED |
| 20 | M · 2-3 FED | 44 | L · 3-4.5 FED |
| 21 | L · 2.5-3.5 FED | 45 | XL · 3.5-5.5 FED |
| 22 | M · 2-3 FED | 46 | XL · 3.5-5 FED |
| 23 | M · 2-3 FED | 47 | XL · 4-6 FED |
| 24 | L · 2.5-3.5 FED | 48 | XL · 4-6 FED |

The estimate on each individual phase specification is authoritative for that phase. The index above is a scheduling summary and must be updated whenever a phase estimate changes.

## 14. Phase dependency and execution map

The **authoritative implementation order is numeric and sequential: Phase 01 -> Phase 02 -> ... -> Phase 48**.

Some phases have narrower technical dependencies and could theoretically be developed in parallel, but this programme intentionally does not use that as its delivery model. Every phase inherits all completed earlier programme contracts, quality gates, migrations and lessons. A later numbered phase must therefore not be started or marked complete while an earlier numbered phase remains incomplete.

The execution spine is:

```text
01 Engineering Constitution
 -> 02 Target Package Architecture
 -> 03 Quality Gate Repair & Expansion
 -> 04 Typed Contract Foundation
 -> 05 Data Access Contract Refactor
 -> 06 Catalog & Compatibility Decomposition
 -> 07 Semantic Package Decomposition
 -> 08 Application Shell Architecture
 -> 09 State Persistence Architecture
 -> 10 Analytics Domain Package Migration
 -> 11 Presentation Architecture
 -> 12 Visualization Contract Architecture
 -> 13 Plotly Adapter & Typed Figure Model
 -> 14 Visualization Primitive Library
 -> 15 Analytical Component System
 -> 16 Design System & Responsive Layout
 -> 17 Tooltip & Interaction Framework
 -> 18 Analytical Loading & Query Orchestration
 -> GATE A

 -> 19 Overview Structural Migration
 -> 20 Overview Financial State Intelligence
 -> 21 Overview Attribution & Decision Cockpit
 -> 22 Household Architecture Migration
 -> 23 Household Income Intelligence
 -> 24 Household Expense Intelligence
 -> 25 Household Budget Intelligence
 -> 26 Household Cashflow Intelligence
 -> 27 Household Transactions & Evidence
 -> 28 Wealth Structural Migration
 -> 29 Net Worth & Attribution Intelligence
 -> 30 Wealth Allocation & Liquidity Intelligence
 -> 31 Wealth Risk & Growth Intelligence
 -> 32 Investments Structural Migration
 -> 33 Investment Allocation Intelligence
 -> 34 Investment Performance Intelligence
 -> 35 Investment Risk Intelligence
 -> 36 Investment Lots Intelligence
 -> 37 Investment Tax & Harvesting Intelligence
 -> 38 Investment Realized, Reconciliation & Evidence Intelligence
 -> GATE B

 -> 39 Tax Structural Migration
 -> 40 Tax Position & Composition Intelligence
 -> 41 Tax Reconciliation Intelligence
 -> 42 Tax Events & Harvesting Intelligence
 -> 43 FIRE Structural & Analytical Upgrade
 -> 44 FIRE Simulation & Scenario Intelligence
 -> 45 Operations Workbench Upgrade
 -> 46 Explorer Workbench Upgrade
 -> 47 Reports & Export Unification
 -> GATE C

 -> 48 Enterprise Hardening & Final Convergence
 -> GATE D
```

Technical dependencies still matter inside that sequence. For example, Phase 36 Lots consumes the typed Investments foundation established by Phase 32 and the portfolio/performance/risk contracts established by Phases 33-35. The sequential execution rule simply removes ambiguity about whether intervening phases may be skipped.

## 15. Phase gates

### Gate A: Phase 18
**Architecture & Design-System Gate**

Required:
- package boundaries established,
- typed-contract policy operational,
- quality tooling repaired,
- visualization/presentation foundations available,
- shared interaction/design systems available,
- no new structural debt introduced.

### Gate B: Phase 38
**Core Financial Workbench Gate**

Required:
- Overview,
- Household,
- Wealth,
- Investments

are migrated and analytically enriched under the new architecture.

### Gate C: Phase 47
**Functional Completion Gate**

Required:
- Tax,
- FIRE,
- Operations,
- Explorer,
- Reports

are complete and aligned to shared contracts.

### Gate D: Phase 48
**Enterprise Certification Gate**

Required:
- repository-wide quality, architecture, typing, visual and performance standards pass.

## 16. Phase document contract

Every phase document must contain, where applicable:

1. Objective
2. Dependencies
3. Current-state baseline
4. Target state
5. In scope
6. Out of scope
7. Architecture and ownership changes
8. Files/packages affected
9. Data contracts
10. Typed contracts
11. Analytical specification
12. KPI specification
13. Visualization specification
14. Layout specification
15. Tooltip/interaction behaviour
16. Null/error/loading behaviour
17. Performance requirements
18. Migration strategy
19. Testing requirements
20. Documentation requirements
21. Acceptance criteria
22. Non-goals / anti-scope-creep guardrails

Sections that are irrelevant to a pure infrastructure phase may be omitted, but implementation ambiguity may not be introduced by omission.

## 17. Programme definition of done

Studio 2.0 is complete only when:

- current useful analytical capability is retained or superseded,
- analytical depth is materially increased,
- page hierarchy and UX are materially improved,
- Core 12.3.5 remains authoritative and read-only,
- oversized modules are decomposed into coherent packages,
- dependency rules are machine-enforced,
- internal `Any` and internal suppressions are effectively eliminated,
- typed DTOs/protocols exist at analytical and visualization boundaries,
- report and interactive visuals share consistent analytical contracts,
- documentation standards are enforced,
- visual regression and performance coverage exist,
- final quality gates pass without checker-gaming.

The target is not merely a dashboard suite. It is a **PFETL Financial Intelligence Workbench** whose repository quality is itself part of the product.


## 18. Programme operating model

This section governs how the 48 phases are executed. It is authoritative for all batches.

### 18.1 Authority hierarchy

The implementation authority order is:

1. Programme README
2. Current phase document
3. Existing codebase and tests

The README owns programme-wide invariants and governance.

The phase document owns phase-specific implementation detail.

The codebase remains the factual source for exact current behaviour, current APIs, file paths, runtime integration and existing tests.

### 18.2 Conflict resolution

If these sources disagree:

1. An explicit phase specification wins over general programme wording for implementation detail owned by that phase.
2. Programme invariants win over accidental current implementation.
3. Existing code behaviour wins where the phase explicitly requires behaviour preservation and the planning docs are silent.
4. PFETL Core 12.3.5 financial truth always wins over Studio assumptions.

If implementation uncovers a genuine contradiction, the planning artifact must be amended explicitly. The implementer must not silently choose an interpretation.

### 18.3 Phase execution protocol

Every phase follows this sequence unless the phase specifies a safer alternative:

1. Read this README.
2. Read the complete phase document.
3. Inspect the codebase at the phase starting point.
4. Run or establish characterization tests for behaviour that must be preserved.
5. Create or stabilize the target contracts.
6. Implement or migrate incrementally.
7. Remove obsolete code and temporary compatibility paths owned by the phase.
8. Run phase-specific tests.
9. Run all applicable quality gates.
10. Produce the completion evidence required by the phase.
11. Verify every acceptance criterion.
12. Only then mark the phase complete.

A phase is not complete merely because the application starts successfully.

### 18.4 Behaviour-preserving refactor rule

Structural phases default to:

characterize -> decompose/move -> prove parity -> later enrich

Do not combine unrelated architecture, analytical and visual redesign changes in one migration merely for convenience.

A phase may combine structural and product change only when the phase explicitly owns both and specifies tests for both.

### 18.5 Compatibility shim rule

Temporary compatibility shims are permitted only to avoid unsafe big-bang migrations.

Every shim must identify:

- old API,
- new API,
- owning phase,
- removal phase,
- parity test.

A shim must not become permanent simply because later code still imports it.

### 18.6 Architecture amendment rule

After Phase 02, shared architecture is considered stable.

A later phase may amend it only when all of the following are true:

- the current contract blocks a correct implementation,
- the limitation is documented,
- the amendment is minimal,
- all dependent modules are identified,
- architecture tests are updated,
- planning documents are reconciled,
- no silent parallel architecture is created.

No later phase may casually create a new top-level package or bypass an established layer.

### 18.7 Scope-control rule

A phase must not opportunistically refactor unrelated areas.

If adjacent debt is discovered:

- fix it only when required to satisfy the current phase contract,
- otherwise assign it to the future phase that owns that responsibility.

The programme is intentionally broad. Uncontrolled "while we are here" work is considered scope leakage.

---

## 19. Batch review protocol

The programme is written and implemented batch-wise.

After each batch, perform a formal review before advancing.

The review must verify:

- every phase acceptance checklist is complete,
- no phase left unresolved architecture decisions,
- applicable full quality gates pass,
- package/dependency direction has not drifted,
- typing debt has decreased or remained within approved boundary debt,
- compatibility shims have clear owners,
- no useful analytics were silently lost,
- the programme dependency map still reflects reality,
- future phase documents need amendment only where implementation evidence justifies it.

The next batch should not begin with known foundational ambiguity.

### 19.1 Recorded programme QA checkpoints

Formal cross-programme QA reports are stored under:

```text
.planning/studio-2.0/qa/
```

Recorded checkpoints:

- `phase-38-programme-qa.md` - full README + Phase 01-38 coherence, rigor, visual-grammar and execution-flow review completed before Batch 5.
- `batch-5-review.md` - Phase 39-47 specialist-workbench review against the Phase-38 baseline.
- `final-programme-qa.md` - fresh README + Phase 01-48 programme QA completed after Phase 48 authoring; this is the authoritative documentation-lock checkpoint.

The final programme QA certifies documentation coherence and implementation readiness. It does not claim that Gate A/B/C/D have operationally passed before the specified code, test, performance, visual-regression and export checks are actually executed.

---

## 20. Phase specification quality standard

A phase document is an implementation specification, not a roadmap bullet.

Infrastructure phases may omit irrelevant KPI or visualization sections, but they must still specify implementation deeply enough that architecture decisions are not delegated to the implementer.

Analytical phases must be more detailed still.

### 20.1 KPI specification standard

Every KPI introduced or materially changed must define:

- stable identifier,
- label,
- source dataset,
- source field or semantic metric,
- aggregation,
- period logic,
- comparison rule,
- formatting,
- favorable/unfavorable direction where meaningful,
- null behaviour,
- tooltip content,
- drill target.

### 20.2 Visualization specification standard

Every visual introduced or materially changed must define:

- visual identifier,
- analytical question,
- exact chart type,
- source dataset,
- x encoding,
- y/value encoding,
- grouping,
- sort order,
- color semantics,
- reference lines,
- annotations,
- tooltip payload,
- interaction behaviour,
- cross-filter behaviour,
- responsive behaviour,
- empty/null state,
- drill target,
- information-preservation mapping.

Phrases such as "use an appropriate chart" are not acceptable.

### 20.3 UI/UX specification standard

Page and tab redesign phases must define:

- section order,
- layout hierarchy,
- column proportions where relevant,
- breakpoint behaviour,
- loading sequence,
- tab behaviour,
- dialogs/drawers,
- drill behaviour,
- interaction affordances,
- accessibility constraints,
- state transitions.

Pixel-perfect coordinates are not required unless they materially affect implementation. Page hierarchy is required.

---

## 21. Information-preservation procedure

Existing analytical elements must be classified as one of:

- retain,
- improve,
- merge,
- supersede,
- remove.

Any element classified as supersede or remove must record:

- previous analytical question,
- previous representation,
- previous source,
- replacement,
- information preserved,
- information added,
- reason for change.

A visual must not disappear merely because the redesigned page appears cleaner without it.

---

## 22. Completion evidence standard

Completion evidence is part of implementation, not optional documentation.

Completion evidence is selected from the following categories according to phase ownership:

- test output,
- Mypy/Pyright output,
- architecture-audit output,
- typing-debt report,
- dependency graph,
- migration matrix,
- semantic golden comparison,
- route inventory,
- screenshots or visual-regression evidence,
- query-count or render-performance measurements,
- export samples,
- acceptance checklist.

The phase document specifies exactly which evidence is mandatory.

---

## 23. Definition of Done for every phase

A phase is complete only when all applicable conditions are true:

- implementation matches the phase specification,
- behaviour-preservation requirements are satisfied,
- required tests pass,
- applicable quality gates pass,
- no unapproved typing or suppression debt is introduced,
- ownership documentation is updated,
- compatibility shims owned by the phase are removed or explicitly transferred,
- acceptance criteria are complete,
- completion evidence exists.

---

## 24. Programme certification standard

At the final phase, the programme must demonstrate both product and repository maturity.

Product maturity means:

- analytical breadth is preserved,
- analytical depth is materially increased,
- UI/UX hierarchy is materially improved,
- interaction and drill paths are coherent,
- evidence/provenance remain first-class,
- uncertainty/null states remain truthful,
- reports and interactive analysis are aligned.

Repository maturity means:

- package ownership is obvious,
- large modules have been decomposed where required,
- dependencies are machine-enforced,
- internal Any usage is effectively eliminated,
- internal type/lint suppressions are effectively eliminated,
- semantic contracts are stable,
- visualization contracts are typed,
- quality tooling is correctly wired,
- documentation is enforceable,
- visual regression exists,
- performance/query budgets exist,
- no abandoned migration shims remain.

The final result must be maintainable without relying on knowledge that exists only in the original author's head.
