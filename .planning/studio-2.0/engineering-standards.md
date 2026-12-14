# PFETL Analytics Studio 2.0 — Engineering Constitution

Status: **Authoritative repository engineering constitution**  
Owner: **Phase 01 — Engineering Constitution**  
Applies to: **Phases 02–48 (and all subsequent maintenance of PFETL Financial Intelligence Workbench)**  
Programme anchor: [README.md](README.md)  
Phase specification: [01-engineering-constitution.md](phases/01-engineering-constitution.md)

---

## 1. Purpose, Scope, and Authority

This document is the **single authoritative engineering constitution** for PFETL Analytics Studio 2.0. It converts the Studio 2.0 programme principles into explicit, testable rules, measurable thresholds, review criteria, and formal exception procedures.

### 1.1 Authority and Non-Duplication Rule

- After Phase 01, implementers of Phases 02–48 must not invent ad-hoc definitions of "good architecture", "proper typing", "thin page", "acceptable suppression", or "enterprise grade".
- **No competing standards**: Do not scatter duplicate or competing engineering standards across README fragments, separate ADR files, source-code comments, or ad-hoc linting documents.
- Source-code package and module docstrings must **reference and implement** this constitution; they must not redefine it.
- If a genuine conflict arises between this constitution, a phase specification, and existing code, follow the conflict-resolution hierarchy in [README.md § 18.2](README.md#182-conflict-resolution) and amend the planning artifact explicitly rather than choosing silently.

---

## 2. Core Authority and Read-Only Invariant

### 2.1 PFETL Core Remains Authoritative

PFETL Core (`personal-finance-etl 12.3.5`) is the sole authority for:

- ingestion and normalization,
- reconciliation,
- accounting classification,
- FIFO / lot math,
- XIRR and benchmark methodology,
- FX attribution,
- tax classification and estimation,
- wealth calculations,
- FIRE calculations,
- provenance and lineage,
- authoritative analytical outputs.

### 2.2 Studio Permitted vs. Prohibited Responsibilities

| Studio May | Studio Must Not |
|---|---|
| Read Core outputs through typed read-only ports | Import `personal_finance_etl` |
| Normalize Core outputs into typed view models / DTOs | Recompute Core financial truth independently |
| Calculate presentation-only deltas where semantics are already defined | Create a competing tax engine or portfolio-return engine |
| Combine already-authoritative measures for display | Mutate PFETL DuckDB, the Control Plane, Settings, or FinancialRules |
| Apply user-selected filters and periods | Request Core schema churn merely to support presentation |
| Create Studio-owned semantic metadata and Studio-owned persistence | Alter Core data simply because a visual wants a different shape |

### 2.3 Read-Only Data Boundary

No module outside the `data` boundary may open DuckDB or Control Plane SQLite connections directly.

**Forbidden:**
```python
# presentation/pages/investments.py
duckdb.connect(...)
```

**Required direction:**
```text
page
  -> analytics service
      -> typed query port
          -> read-only adapter
```

---

## 3. Architectural Dependency Direction and Forbidden Imports

### 3.1 Legal Dependency Hierarchy

All production packages must obey the strict downward dependency direction:

```text
runtime / presentation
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
data contracts / adapters
```

Visualization is a horizontal presentation-independent capability consumed by `presentation` and `reports`:

```text
analytics DTOs
      |
      v
visualization contracts
      |
      v
visualization builders / adapters
      |                 |
      v                 v
presentation         reports
```

### 3.2 Explicit Forbidden Import Matrix

Phase 03 architecture tests must machine-enforce the following forbidden import rules:

| Source Layer | Forbidden Imports |
|---|---|
| `data` | `presentation`, `pages`, `nicegui`, `reports`, `analytics` services |
| `semantic` | `nicegui`, `presentation`, `runtime` server/tray |
| `analytics` | `nicegui`, `presentation` pages, `reports` exporters |
| `visualization` contracts | `nicegui`, database readers, `persistence` |
| `visualization` builders | database readers, `persistence`, `application` session |
| `presentation` | direct DuckDB / SQLite readers |
| `persistence` | `presentation` pages, `visualization` |
| `reports` | direct Core mutation, independent financial methodology |

### 3.3 Thin Pages Rule

Page modules compose workspaces. They **must not** own:

- raw SQL,
- financial calculations,
- domain aggregation semantics,
- generic Plotly figure construction,
- persistence logic,
- reusable UI primitives.

---

## 4. Design Principles (SOLID, DRY, KISS, YAGNI)

This constitution explicitly rejects **"abstraction theatre"** and **"SOLID theatre"**. Interfaces, protocols, and indirection must exist only because they protect a boundary, permit substitution, improve testability, or express a reusable contract.

### 4.1 SOLID Interpretation

- **SRP (Single Responsibility Principle)**: A module, class, or function has one reason to change:
  - a page renderer changes when UX composition changes;
  - a query adapter changes when a SQL query or projection changes;
  - a chart builder changes when visualization semantics change;
  - a metric declaration changes when semantic metadata changes.
  - A module that changes for all four reasons violates SRP.
- **OCP (Open/Closed Principle)**: Introduce extension points (registries) only where repeated additions are expected:
  - metric registries,
  - dataset registries,
  - visualization pattern registries,
  - report block registries.
  - Do **not** add plugin interfaces or abstract factories to code with a single stable implementation.
- **LSP (Liskov Substitution Principle)**: Implementations of a `Protocol` or port must preserve behavioral contracts (e.g., a `DuckDBQueryPort` implementation must not return mutable shared state if fakes/tests return immutable results).
- **ISP (Interface Segregation Principle)**: Consumers receive the smallest interface they require (e.g., a period resolver receives a minimal query port with `table_exists`, `fetch_one`, `fetch_all`, not a full `DuckDBReader`).
- **DIP (Dependency Inversion Principle)**: Higher-level analytical services depend on protocols/contracts, not concrete database readers or UI framework classes.

### 4.2 DRY Interpretation

DRY applies to **knowledge**, not mechanical line similarity.

- **Must be centralized when repeated**:
  - semantic metric meaning,
  - financial formatting rules,
  - period comparison logic,
  - common loading/error behaviour,
  - common chart container behaviour,
  - query capability contracts,
  - typed JSON representation.
- **May remain duplicated when it improves clarity**:
  - small one-off layout fragments,
  - simple explicit transformations with distinct domain meaning,
  - test setup where shared abstraction would obscure test intent.
- **Prohibited**: Extracting a helper solely because two lines look syntactically similar.

### 4.3 KISS and YAGNI

Prefer the simplest typed structure that satisfies the current phase contract. Do not build speculative multi-backend abstractions, unused configuration hooks, or generic frameworks ahead of a concrete phase requirement.

---

## 5. Naming and Public API / Barrel-Export Standards

### 5.1 Packages

- Use `lower_snake_case` domain-oriented nouns (e.g., `analytics/investments/performance/`, `visualization/primitives/`, `presentation/components/`).
- Avoid dumping-ground packages (`helpers/`, `common_utils/`, `misc/`, `stuff/`) unless ownership is genuinely generic and explicitly documented.

### 5.2 Modules

Prefer short, stable role names within domain directories:

- `models.py`
- `contracts.py`
- `queries.py`
- `service.py`
- `selectors.py`
- `repository.py`
- `adapters.py`
- `builders.py`
- `formatting.py`

Avoid compound filenames that compensate for a flat package structure (e.g., `household_budget_cashflow_query_helpers.py`).

### 5.3 Classes, Functions, and IDs

- **Classes**: Express concrete responsibility (e.g., `InvestmentPerformanceService`, `ReportRunRepository`, `CatalogCompatibilityEvaluator`). Avoid vague suffixes (`Manager`, `Helper`, `Processor`, `Engine`) unless the domain meaning is explicit.
- **Functions**: Use verb phrases (e.g., `resolve_period`, `query_portfolio_history`, `build_allocation_figure`, `map_tax_summary_row`).
- **Machine-readable IDs**: Use `lower_snake_case` and treat as stable once public (e.g., `portfolio_xirr`, `market_net_worth`, `tax_estimate_complete`).

### 5.4 Public API and Barrel-Export Policy

- Massive `__init__.py` re-export surfaces are **prohibited**.
- A package `__init__.py` may re-export only:
  - its primary public service,
  - its primary public models,
  - its stable registry contract.
- Do **not** re-export internal chart helpers, internal query helpers, or internal DTOs from `__init__.py`.
- Prefer explicit domain imports (e.g., `from pfetl_analytics_studio.analytics.wealth.models import NetWorthSnapshot`).

---

## 6. Module-Size and Complexity Policy

Module size is an architectural design signal, not a mechanical code-golf target:

| Module Size | Policy |
|---:|---|
| `< 500` lines | Normal |
| `500–900` lines | Review responsibility cohesion |
| `900–1,200` lines | Decomposition expected unless explicitly justified |
| `> 1,200` lines | Must be decomposed or receive an explicit architecture exception |

### 6.1 Complexity and Suppression Rules

- Pylint `too-many-lines` must **not** be globally disabled or added to new/migrated modules.
- `too-many-statements` must trigger a decomposition review; long functions may remain only when a linear declarative specification is demonstrably clearer than fragmentation, and must include a concise justification comment.
- Orchestration functions should generally remain readable within one screenful of logical sections.

---

## 7. Typing and Suppression Policy

Type-checker success (`mypy` / `pyright` exit code 0) is **not** equivalent to sound typing. Types must express the real domain contract.

### 7.1 `Any` Policy

`Any` is permitted **only** at unavoidable dynamic boundaries:

1. Third-party libraries with unusable or incomplete typing.
2. Unvalidated raw external payloads immediately before parsing.
3. Framework callback boundaries where the framework does not provide concrete types.

`Any` is **prohibited by default** in:

- semantic contracts,
- analytics DTOs,
- analytics service public methods,
- visualization contracts,
- page view models,
- persistence records.

### 7.2 Preferred Typing Constructs

- **`object`**: Use when a value is unknown and must be narrowed before use.
- **`Protocol`**: Prefer for read-only structural consumption contracts (e.g., chart builders consuming the smallest useful protocol such as `PortfolioReturnPoint` rather than full domain aggregates).
- **Immutable `dataclass(frozen=True, slots=True)`**: Prefer for lightweight internal DTOs.
- **Pydantic `BaseModel`**: Prefer where runtime validation or serialization boundaries justify it.
- **`TypedDict`**: Prefer for stable dictionary-shaped external structures.
- **`StrEnum`, type aliases, `NewType`**: Use where closed sets or semantically distinct identifiers benefit from stronger typing.
- **Boundary conversion**: Raw database dictionaries must be converted into typed DTOs close to the query boundary.
- **JSON-like data**: Use an explicit recursive JSON type alias (`JsonValue` / `JsonObject`) rather than `dict[str, Any]`.

### 7.3 `cast()` Policy

`cast()` is permitted **only** when all four conditions hold:

1. Runtime type is guaranteed elsewhere.
2. The static type checker cannot infer that guarantee.
3. The `cast()` is localized to the narrowest possible expression.
4. The reason is obvious or documented in a brief inline comment.

`cast(ExpectedType, arbitrary_value)` without a runtime guarantee is **forbidden**.

### 7.4 Suppression Classification (Categories A, B, C)

Every `# type: ignore`, `# pyright: ignore`, `# noqa`, and Pylint disable belongs to one of three categories:

| Category | Meaning | Policy |
|---|---|---|
| **A** | Missing third-party typing | Allowed **only** at the adapter/import boundary (e.g., `import xlsxwriter  # type: ignore[import-untyped]`) |
| **B** | Dynamic framework API mismatch | Allowed **only** when localized to an adapter, justified with a comment, and tracked |
| **C** | Internal architecture or contract mismatch | **Strictly forbidden** — must be fixed structurally (e.g., narrowing the contract) |

---

## 8. Exception-Handling Policy

- **Typed lower layers**: `data`, `semantic`, and `analytics` layers must raise known, typed domain/data exceptions for expected failure modes.
- **Broad `except Exception` barriers**: Permitted **only** at:
  - top-level UI fault barriers,
  - runtime process boundaries (CLI, server, tray),
  - external-library cleanup boundaries.
- **No silent swallowing**: Never use `except Exception` to avoid understanding expected domain failures, and never swallow errors into blank/empty UI.
- **User-facing state conversion**: `presentation` must convert technical failures into explicit typed UI states:
  - `unavailable`,
  - `locked`,
  - `incompatible`,
  - `failed`,
  - `partial`.

---

## 9. Documentation Standards

Studio must mirror PFETL Core's documentation convention exactly: **NumPy-style docstrings**, enforced by Ruff (`pydocstyle` NumPy convention + `D417`) and the AST documentation auditor.

### 9.1 Package Ownership Docstrings

Every package `__init__.py` **must** contain both `Owns` and `Does not own` sections describing architectural responsibility (not restating filenames):

```python
"""<One-line package purpose>.

Owns
----
- ...

Does not own
-------------
- ...
"""
```

### 9.2 Architecture-Significant Module Docstrings

Modules that define a meaningful architectural boundary must use the same `Owns` / `Does not own` block. Simple leaf modules may use a concise NumPy-style module docstring when ownership is already unambiguous from the package contract.

### 9.3 Public API Docstrings

All public classes, functions, methods, protocols, and properties require meaningful NumPy-style docstrings with `Parameters` and `Returns` sections where applicable. Complex internal logic requires documentation when financial meaning, null semantics, architectural constraints, or non-obvious trade-offs are not evident from code.

### 9.4 Comments and Semantic Wording

- Comments must explain **why**, not syntax:
  - **Good**: `# XIRR is non-additive. Preserve the latest valid observation rather than averaging monthly percentages.`
  - **Bad**: `# Loop over rows.`
- **No programme vocabulary in production code, tests, or scripts**: Never reference `Phase XX`, `Studio 2.0`, or migration batch numbers inside `src/`, `tests/`, or `scripts/` docstrings, comments, or identifiers. Describe the **domain or architectural responsibility** semantically instead.

---

## 10. Refactor Safety and Information-Preservation Policy

### 10.1 Structural Refactor Sequence

Every structural phase must follow this behaviour-preserving sequence (`characterize -> decompose/move -> prove parity -> later enrich`):

1. Characterize existing behaviour with tests.
2. Create target package and typed contracts.
3. Migrate one responsibility at a time.
4. Introduce temporary compatibility shims only where required to avoid unsafe big-bang migrations (each shim must document: old API, new API, owning phase, removal phase, and parity test).
5. Remove temporary shims in their designated removal phase.
6. Run the full quality gate.
7. Confirm no user-visible behaviour change unless the phase explicitly owns a product change.

Do **not** combine unrelated architectural migration, analytical changes, and visual redesign in one uncoordinated step.

### 10.2 Information-Preservation Policy

In product-facing phases, every existing useful analytical element must be explicitly classified as:

- `retain`,
- `improve`,
- `merge`,
- `supersede`, or
- `remove` (duplicate/non-useful only).

Every `supersede` or `remove` decision must document:

1. previous analytical question,
2. previous representation and data source,
3. replacement,
4. proof that information is preserved or intentionally retired.

A visual or KPI must never disappear silently because a redesigned page looks cleaner without it.

---

## 11. Performance and UI/UX Quality Policy

### 11.1 Performance Budgets and Query Discipline

Analytical richness must not cause uncontrolled query growth. Every domain/page phase must document:

- primary query surfaces,
- expected query count or query groups,
- cache usage (run/profile-aware cache semantics),
- lazy-loading boundaries (inactive/deep tabs),
- table row limits / bounded drill payloads,
- heavy-render guards.

### 11.2 UI/UX Quality Invariants

All UI phases must preserve:

- **Truthful null and uncertainty states**: Never coerce `unavailable`, `incomplete`, `not applicable`, `incompatible`, `locked`, or `error` (such as unavailable XIRR or tax estimates) to `0`.
- **Semantic color usage** and accessible contrast.
- **Consistent loading, empty, error, and locked states** (never silent empty space on failure).
- **Desktop-first responsive layout** with readable analytical density.
- **Progressive disclosure** rather than information deletion.
- **Deterministic drill and cross-filter behaviour** documented per visual.
- **Tooltips as data contracts**: Where relevant, include raw value, share/contribution, comparison, target/benchmark, rank, delta, methodology, completeness state, and provenance context.

---

## 12. Testing Taxonomy

All Studio 2.0 tests belong to one of these 13 explicit layers:

| Test Layer | Purpose |
|---|---|
| **Unit** | Deterministic helper, model, and pure transformation behaviour |
| **Contract** | Typed ports, registry invariants, and adapter compliance |
| **Query** | SQL projections, filtering, and null/completeness handling |
| **Semantic** | Metric, dataset, filter, additivity, and period semantics |
| **Analytical invariant** | Financial reconciliation and display invariants |
| **Component** | Reusable UI and visual component behaviour |
| **Page smoke** | Route and workspace rendering without runtime faults |
| **Architecture** | Machine-enforced forbidden dependency and import direction rules |
| **Typing debt** | Enforcement of `Any`, `cast()`, and Category A/B/C suppression policy |
| **Visual regression** | Snapshot/rendered verification of representative views |
| **Performance** | Query-count and render-time budget verification |
| **Integration** | Cross-layer end-to-end analytical and persistence behaviour |
| **Export** | PDF, PPTX, XLSX, CSV, and static-report parity with interactive analytics |

---

## 13. Architecture Amendment Process and Phase Definition of Done

### 13.1 Architecture Amendment Process

After Phase 02 locks the target package tree, shared architecture is stable. A later phase may amend it **only** when all five conditions are satisfied:

1. The existing contract demonstrably prevents correct implementation.
2. The phase explicitly documents the limitation.
3. The amendment is minimal and includes full migration impact.
4. Architecture tests are updated to reflect the amended boundary.
5. All dependent planning documents and code are reconciled (no silent parallel architecture and no ad-hoc top-level packages).

### 13.2 Phase Definition of Done

A Studio 2.0 phase is complete **only** when:

- implementation matches the phase specification,
- behaviour-preservation and information-preservation requirements are satisfied,
- required tests across applicable taxonomy layers pass,
- applicable quality gates pass without checker-gaming or unapproved Category C suppressions,
- package/module `Owns` / `Does not own` documentation is updated,
- compatibility shims owned by the phase are removed or explicitly transferred,
- every acceptance criterion is verified,
- required completion evidence is produced.
