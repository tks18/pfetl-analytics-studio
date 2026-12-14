# Phase 01 - Engineering Constitution

Status: **Implementation specification**  
Estimated implementation effort: **S | 0.5-1 focused engineering days (FED)**  
Batch: **1 - Engineering foundations**  
Baseline: **pfetl-analytics-studio 1.2.4**  
Core baseline: **personal-finance-etl 12.3.5**  
Depends on: **Programme README only**  
Produces contracts consumed by: **Phases 02-48**

## 1. Objective

Create the repository-level engineering constitution that every later Studio 2.0 phase must obey.

This phase is not a generic standards exercise. It converts the programme principles into explicit implementation rules, measurable constraints, review criteria, and exception procedures. After this phase, later implementers must not decide for themselves what "good architecture", "proper typing", "thin page", "acceptable suppression", or "enterprise grade" means.

The constitution must make those decisions once.

## 2. Why this phase exists

Studio 1.2.4 already has strong ingredients:

- Ruff linting and formatting,
- strict Mypy,
- strict Pyright,
- Pylint,
- Pytest,
- module/package ownership comments,
- read-only data access,
- typed analytical models,
- semantic registries,
- substantial regression tests.

The problem is that several important engineering expectations are currently implicit or inconsistently enforced.

Examples from the baseline:

| Baseline issue | Why it matters |
|---|---|
| `pages/operations.py` disables `too-many-lines` | Structural debt is being suppressed rather than removed. |
| Multiple page functions disable `too-many-statements` | Page composition has absorbed too many responsibilities. |
| Several chart functions accept `Any` or `Sequence[Any]` | Input contracts are not machine-checkable. |
| Report/Plotly boundaries use `dict[str, Any]` broadly | Dynamic-library uncertainty leaks into application code. |
| `type: ignore` and Pyright ignores exist in internal call sites | Strict typing can be bypassed without a documented policy. |
| No architecture-import test exists | Documented package boundaries can silently regress. |
| No typing-debt gate exists | A "green" type checker can still hide weak contracts. |
| Documentation auditor is not yet correctly wired to Studio | Document quality is not actually guaranteed. |

The constitution must prevent these patterns from reappearing during the redesign.

## 3. Scope

### 3.1 In scope

This phase locks:

- architectural dependency direction,
- package ownership rules,
- public API rules,
- SOLID/SRP/DRY/KISS/YAGNI interpretation,
- naming conventions,
- module-size guidance,
- typing standards,
- suppression policy,
- exception-handling policy,
- documentation rules,
- test-layer taxonomy,
- refactor safety rules,
- Core/Studio contract rules,
- information-preservation requirements,
- performance and UI quality expectations,
- Definition of Done rules for later phases,
- architecture amendment procedure.

### 3.2 Out of scope

Do not in this phase:

- move production modules,
- rename runtime packages,
- rewrite pages,
- introduce new metrics,
- add visualizations,
- change Core tables,
- alter analytical semantics,
- refactor state/catalog/semantic code,
- redesign UI components.

Those changes belong to later phases.

## 4. Required repository artifact

The implementation must create one authoritative engineering standards document under the Studio 2.0 planning root.

Recommended location:

```text
.planning/studio-2.0/engineering-standards.md
```

Do not scatter duplicate standards into:

- README fragments,
- multiple ADR files,
- source-code comments,
- separate linting documents.

Source-code package docstrings should reference and implement the constitution, not redefine it.

## 5. Architectural principles

### 5.1 Core authority

PFETL Core is authoritative for:

- ingestion,
- reconciliation,
- accounting classification,
- FIFO/lot math,
- XIRR and benchmark methodology,
- FX attribution,
- tax classification and estimation,
- wealth calculations,
- FIRE calculations,
- provenance,
- authoritative analytical outputs.

Studio may:

- read Core outputs,
- normalize them into typed view models,
- calculate presentation-only deltas where semantics are already defined,
- combine already-authoritative measures for display,
- apply user-selected filters/periods,
- create Studio-owned metadata.

Studio must not:

- duplicate Core financial methodology,
- create a competing tax engine,
- create a competing portfolio-return engine,
- mutate Core stores,
- alter Core data simply because a visual wants a different shape.

### 5.2 Read-only invariant

No module outside the data boundary may create direct DuckDB or Control Plane connections.

Forbidden example:

```python
# presentation/pages/investments.py
duckdb.connect(...)
```

Required direction:

```text
page
  -> analytics service
      -> typed query port
          -> read-only adapter
```

### 5.3 Dependency direction

The constitution must define the legal dependency graph.

Target logical direction:

```text
runtime/presentation
        |
        v
application
        |
        v
analytics
        |
        v
semantic
        |
        v
data contracts/adapters
```

Visualization is consumed by presentation and reports:

```text
analytics DTOs
      |
      v
visualization contracts
      |
      v
visualization builders/adapters
      |                 |
      v                 v
presentation         reports
```

### 5.4 Explicit forbidden imports

At minimum the constitution must forbid:

| Source layer | Forbidden imports |
|---|---|
| data | presentation, pages, NiceGUI, reports, analytics services |
| semantic | NiceGUI, presentation, runtime server/tray |
| analytics | NiceGUI, presentation pages, report exporters |
| visualization contracts | NiceGUI, database readers, persistence |
| visualization builders | database readers, persistence, application session |
| presentation | direct DuckDB/SQLite readers |
| persistence | presentation pages, visualization |
| reports | direct Core mutation, independent financial methodology |

Architecture tests introduced in Phase 03 must encode these rules.

## 6. SOLID interpretation

The constitution must explicitly avoid "SOLID theatre".

### 6.1 SRP

A module/class/function has one reason to change.

Examples:

- a page renderer should change because UX composition changes,
- a query adapter should change because a query/projection changes,
- a chart builder should change because visualization semantics change,
- a metric declaration should change because semantic metadata changes.

A module that changes for all four reasons violates SRP.

### 6.2 OCP

Use extension points only where repeated additions are expected.

Good candidates:

- metric registries,
- dataset registries,
- visualization pattern registries,
- report block registries.

Do not add plugin interfaces to code that has one stable implementation.

### 6.3 LSP

Protocols/implementations must preserve behavioural contracts.

Example:

A `DuckDBQueryPort` implementation cannot silently return mutable shared state if tests/fakes return immutable results.

### 6.4 ISP

Consumers receive the smallest interface they require.

Example:

A period resolver should not require a full `DuckDBReader` if it only needs:

- `table_exists`,
- `fetch_one`,
- `fetch_all`.

### 6.5 DIP

Higher-level analytical services depend on protocols/contracts, not concrete DB or UI classes.

## 7. DRY interpretation

DRY applies to **knowledge**, not every repeated line.

Must be centralized when repeated:

- semantic metric meaning,
- financial formatting rules,
- period comparison logic,
- common loading/error behaviour,
- common chart container behaviour,
- query capability contracts,
- typed JSON representation.

May remain duplicated when it improves clarity:

- small one-off layout fragments,
- simple explicit transformations with different domain meaning,
- test setup where abstraction would obscure intent.

The constitution must prohibit "helper extraction only because two lines look similar".

## 8. Naming standards

### 8.1 Packages

- lower snake case,
- nouns/domains,
- stable names,
- no "utils" package as a dumping ground.

Allowed examples:

```text
analytics/investments/performance/
visualization/primitives/
presentation/components/
```

Avoid:

```text
helpers/
common_utils/
misc/
stuff/
```

unless ownership is truly generic and documented.

### 8.2 Modules

Prefer role names within a domain:

```text
models.py
contracts.py
queries.py
service.py
selectors.py
repository.py
adapters.py
builders.py
formatting.py
```

Avoid compound names that indicate package flattening:

```text
household_budget_cashflow_query_helpers.py
```

### 8.3 Classes

Class names must express responsibility:

```text
InvestmentPerformanceService
ReportRunRepository
CatalogCompatibilityEvaluator
```

Avoid:

```text
Manager
Helper
Processor
Engine
```

unless the domain meaning is explicit.

### 8.4 Functions

Functions use verb phrases:

```text
resolve_period
query_portfolio_history
build_allocation_figure
map_tax_summary_row
```

### 8.5 IDs

Machine-readable IDs use lowercase snake case and are stable once public:

```text
portfolio_xirr
market_net_worth
tax_estimate_complete
```

## 9. Module-size and complexity policy

The following are review thresholds, not arbitrary hard limits:

| Size | Policy |
|---:|---|
| < 500 lines | Normal |
| 500-900 | Review responsibility cohesion |
| 900-1,200 | Decomposition expected unless justified |
| > 1,200 | Must be decomposed or receive explicit architecture exception |

Pylint `too-many-lines` must not be globally disabled.

Function complexity guidance:

- orchestration functions should generally remain readable in one screenful of logical sections,
- `too-many-statements` should trigger decomposition review,
- long functions may remain when a linear declarative specification is clearer than fragmentation, but require justification.

## 10. Typing policy

### 10.1 Core rule

Type-checker success is not enough.

Types must express the real contract.

### 10.2 `Any`

`Any` is allowed only at unavoidable dynamic boundaries.

Approved categories:

1. third-party library with unusable/incomplete typing,
2. unvalidated raw external payload before parsing,
3. framework callback boundary where the framework does not provide concrete types.

`Any` is prohibited by default in:

- semantic contracts,
- analytics DTOs,
- analytics service public methods,
- visualization contracts,
- page view models,
- persistence records.

### 10.3 `object`

Use `object` when the value is unknown and must be narrowed before use.

### 10.4 `cast()`

Allowed only when:

- runtime type is guaranteed elsewhere,
- checker cannot infer that guarantee,
- the cast is local,
- the reason is obvious or documented.

Forbidden:

```python
value = cast(ExpectedType, arbitrary_value)
```

when no runtime guarantee exists.

### 10.5 Suppressions

Every suppression belongs to one category:

| Category | Meaning | Policy |
|---|---|---|
| A | missing third-party typing | allowed only at adapter/import boundary |
| B | dynamic framework API mismatch | localized, justified, tracked |
| C | internal contract mismatch | forbidden |

Examples:

Allowed candidate:

```python
import xlsxwriter  # type: ignore[import-untyped]
```

Not allowed:

```python
service(profile)  # type: ignore[arg-type]
```

The latter must be solved by narrowing the profile contract.

### 10.6 Protocols

Prefer Protocols for read-only structural consumption.

Example:

```python
class PortfolioReturnPoint(Protocol):
    date: date
    xirr: float | None
    benchmark_xirr: float | None
```

Chart builders should consume the smallest useful protocol rather than entire domain objects when reuse is intended.

## 11. Exception-handling policy

### 11.1 Typed lower layers

Data and analytical layers should raise known typed exceptions for expected failure modes.

### 11.2 Broad exception barriers

`except Exception` is acceptable only at:

- top-level UI fault barriers,
- runtime process boundaries,
- external-library cleanup boundaries.

It must not be used to avoid understanding expected domain failures.

### 11.3 User-facing conversion

Presentation converts technical failures into typed UI states:

- unavailable,
- locked,
- incompatible,
- failed,
- partial.

Do not swallow errors and leave empty UI.

## 12. Documentation standards

### 12.1 Documentation convention

Studio must mirror PFETL Core's documentation convention.

The convention is **NumPy-style docstrings**, matching PFETL Core's Ruff/pydocstyle configuration.

Ruff/pydocstyle enforces the NumPy convention. The AST documentation auditor enforces documentation presence and architectural ownership contracts.

### 12.2 Package ownership docstrings

Every package `__init__.py` must use the Core ownership block exactly:

```text
"""<One-line package purpose>.

Owns
----
- ...

Does not own
-------------
- ...
"""
```

Both headings are mandatory.

The wording under each heading must describe architectural responsibility, not restate filenames.

### 12.3 Architecture-significant module docstrings

Modules that define a meaningful architectural boundary should use the same ownership block when useful, matching Core patterns such as `contracts/studio.py` and `application/studio.py`.

Example:

```text
"""<One-line module purpose>.

Owns
----
- ...

Does not own
-------------
- ...
"""
```

Simple leaf modules may use a concise NumPy-style module docstring when ownership is already obvious from the package contract.

### 12.4 Public API docstrings

Public classes, functions, methods, protocols and properties use NumPy style.

Where parameters/returns require explanation, use NumPy sections such as:

```text
Parameters
----------
name : type
    Description.

Returns
-------
type
    Description.
```

Ruff's NumPy pydocstyle configuration and D417 remain authoritative.

### 12.5 Internal documentation

Required for:

- public classes,
- public functions,
- public methods,
- protocol members where semantics are non-obvious.

### 12.4 Comments

Comments must explain why.

Good:

```python
# XIRR is non-additive. Preserve the latest valid portfolio observation
# rather than averaging monthly percentages.
```

Bad:

```python
# Loop over rows.
```

## 13. Public API and barrel-export policy

Massive `__init__.py` export surfaces are prohibited.

A package may re-export:

- primary public service,
- primary public models,
- stable registry contract.

It should not re-export every internal chart, query helper or DTO.

Explicit domain imports are preferred.

## 14. Refactor safety policy

Structural phases follow this sequence:

1. characterize existing behaviour with tests,
2. create target package/contracts,
3. migrate one responsibility at a time,
4. preserve compatibility only where required,
5. remove temporary shim,
6. run full quality gate,
7. confirm no user-visible behaviour change unless phase explicitly owns one.

No "move and redesign everything simultaneously" migrations.

## 15. Information-preservation policy

For product-facing phases, every existing useful analytical element must be classified as:

- retain,
- improve,
- merge,
- supersede,
- remove as duplicate/non-useful.

Any `supersede` or `remove` decision requires:

- old analytical question,
- old data source,
- replacement,
- proof that information is preserved or intentionally retired.

## 16. Performance policy

New analytical richness must not create uncontrolled query growth.

Every later page/domain phase must document:

- primary query surfaces,
- expected query count or query groups,
- cache usage,
- lazy-loading boundaries,
- table row limits,
- heavy-render conditions.

## 17. UI/UX quality policy

Later UI phases must preserve these standards:

- no silent empty space for failed data,
- semantic color use,
- consistent loading/empty/error/locked states,
- responsive desktop-first layout,
- readable dense analytics,
- progressive disclosure instead of information deletion,
- deterministic drill behaviour,
- tooltip content specified as data contract.

## 18. Testing taxonomy

The constitution must define these layers:

| Test layer | Purpose |
|---|---|
| Unit | deterministic helper/model behaviour |
| Contract | typed ports, registry invariants, adapters |
| Query | SQL projections and null handling |
| Semantic | metric/dataset/filter/period meaning |
| Analytical invariant | reconciliation and financial display invariants |
| Component | UI/visual component behaviour |
| Page smoke | route/workspace rendering |
| Architecture | forbidden dependency enforcement |
| Typing debt | Any/suppression policy |
| Visual regression | representative rendered views |
| Performance | query/render budgets |
| Integration | cross-layer behaviour |
| Export | PDF/PPTX/XLSX/CSV/static parity |

## 19. Architecture amendment process

After Phase 02, shared architecture is stable.

A later phase may amend it only when:

1. the existing contract demonstrably prevents correct implementation,
2. the phase explicitly documents the limitation,
3. the change includes migration impact,
4. architecture tests are updated,
5. all dependent docs/code are reconciled.

No ad-hoc package creation.

## 20. Files expected to change

Primary:

```text
.planning/studio-2.0/engineering-standards.md
.planning/studio-2.0/README.md   # only if cross-reference/index needs adjustment
```

Optional only if needed to support machine-readable standards:

```text
tests/architecture/
scripts/
```

Actual enforcement belongs primarily to Phase 03.

## 21. Verification checklist

The implementer must demonstrate:

- standards document exists,
- no duplicated competing standards document exists,
- dependency matrix is explicit,
- Any/suppression rules are explicit,
- module-size rules are explicit,
- documentation rules are explicit,
- Core authority rules are explicit,
- refactor safety sequence is explicit,
- architecture amendment process is explicit,
- test taxonomy is explicit.

## 22. Acceptance criteria

Phase 01 is complete only when all are true:

- [x] one authoritative engineering constitution exists;
- [x] Core/Studio ownership is unambiguous;
- [x] dependency direction and forbidden imports are listed;
- [x] SOLID/SRP/DRY/KISS/YAGNI interpretation is Studio-specific;
- [x] typing rules distinguish legitimate boundaries from internal debt;
- [x] suppression categories A/B/C are defined;
- [x] module-size/complexity guidance is defined;
- [x] exception-handling rules are defined;
- [x] documentation standards are defined;
- [x] public API/barrel export rules are defined;
- [x] refactor safety procedure is defined;
- [x] information-preservation rule is defined;
- [x] performance expectations are defined;
- [x] UI/UX quality expectations are defined;
- [x] test taxonomy is defined;
- [x] architecture amendment process is defined;
- [x] no production behaviour has changed.

## 23. Non-goals

This phase does not:

- solve existing debt,
- move modules,
- rewrite tooling,
- redesign visuals,
- add metrics.

It defines the rules that make those later changes consistent.

## 24. Completion evidence

The phase PR/review must contain:

- link/path to the constitution,
- checklist confirming every section above exists,
- explicit statement that no runtime code behaviour changed,
- reviewer confirmation that later phase docs can reference the constitution without inventing missing standards.
