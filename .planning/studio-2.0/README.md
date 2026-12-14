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

Every package must define ownership boundaries. Public classes/functions require meaningful NumPy-style docstrings. Complex internal logic requires documentation when behaviour, financial meaning, null semantics, architectural constraints or non-obvious trade-offs are not evident from code.

Comments explain **why**, not syntax.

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

Concrete patterns may include lines, areas, bars, lollipops, dot plots, slopegraphs, bullets, gauges, waterfalls, Sankeys, sunbursts, treemaps, heatmaps, calendar heatmaps, scatter/bubble/quadrant views, fan bands, range charts, histograms, box/violin plots, Pareto views, maturity ladders and small multiples.

Uncommon charts are used only when they communicate the underlying structure better than a conventional alternative.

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

The actual authoritative tree is locked by Phase 02.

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

## 14. Phase dependency map

```text
01 Engineering Constitution
 └─> 02 Target Package Architecture
      ├─> 03 Quality Gate Repair & Expansion
      ├─> 04 Typed Contract Foundation
      ├─> 05 Data Access Contract Refactor
      │    └─> 06 Catalog & Compatibility Decomposition
      ├─> 07 Semantic Package Decomposition
      └─> 08 Application Shell Architecture

03 + 04 + 05 + 06 + 07 + 08
 └─> 09 State Persistence Architecture
 └─> 10 Analytics Domain Package Migration
 └─> 11 Presentation Architecture
 └─> 12 Visualization Contract Architecture
      └─> 13 Plotly Adapter & Typed Figure Model
           └─> 14 Visualization Primitive Library
                └─> 15 Analytical Component System
                     └─> 16 Design System & Responsive Layout
                          └─> 17 Tooltip & Interaction Framework
                               └─> 18 Analytical Loading & Query Orchestration

18
 ├─> 19 Overview Structural Migration
 │    └─> 20 Overview Financial State Intelligence
 │         └─> 21 Overview Attribution & Decision Cockpit
 ├─> 22 Household Architecture Migration
 │    ├─> 23 Household Income Intelligence
 │    ├─> 24 Household Expense Intelligence
 │    ├─> 25 Household Budget Intelligence
 │    ├─> 26 Household Cashflow Intelligence
 │    └─> 27 Household Transactions & Evidence
 ├─> 28 Wealth Structural Migration
 │    └─> 29 Net Worth & Attribution Intelligence
 │         └─> 30 Wealth Allocation & Liquidity Intelligence
 │              └─> 31 Wealth Risk & Growth Intelligence
 └─> 32 Investments Structural Migration
      ├─> 33 Investment Allocation Intelligence
      ├─> 34 Investment Performance Intelligence
      ├─> 35 Investment Risk Intelligence
      ├─> 36 Investment Lots Intelligence
      ├─> 37 Investment Tax & Harvesting Intelligence
      └─> 38 Investment Realized & Evidence Intelligence

18
 ├─> 39 Tax Structural Migration
 │    └─> 40 Tax Position & Composition Intelligence
 │         └─> 41 Tax Reconciliation Intelligence
 │              └─> 42 Tax Events & Harvesting Intelligence
 ├─> 43 FIRE Structural & Analytical Upgrade
 │    └─> 44 FIRE Simulation & Scenario Intelligence
 ├─> 45 Operations Workbench Upgrade
 ├─> 46 Explorer Workbench Upgrade
 └─> 47 Reports & Export Unification
      [depends additionally on completed analytical domain migrations]

21 + 27 + 31 + 38 + 42 + 44 + 45 + 46 + 47
 └─> 48 Enterprise Hardening & Final Convergence
```

Phases within a domain may share implementation preparation, but a dependent phase cannot be marked complete before its prerequisite contract is stable.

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
