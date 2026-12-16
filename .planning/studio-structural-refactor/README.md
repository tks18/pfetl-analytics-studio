# PFETL Analytics Studio Structural Refactor Programme

**Golden-master product baseline:** `v1.5.2`  
**Planning branch:** `studio-structural-refactor-programme`  
**Programme type:** structural/code-quality refactor only  
**Product-change budget:** **ZERO**  
**Planning QA:** **PASS — 0 open blockers**

## Mission

Reorganize PFETL Analytics Studio into a maintainable, strongly typed, clearly owned codebase while preserving the existing v1.5.2 product exactly.

The programme exists because Studio has outgrown its current shallow package structure. The application is already feature-rich, visually mature, and functionally useful. The problem to solve is maintainability, not product capability.

The programme therefore changes:

- module/package ownership;
- code location;
- responsibility boundaries;
- internal typing;
- documentation;
- compatibility seams;
- import direction;
- test characterization.

It does **not** intentionally change:

- analytics;
- SQL semantics;
- KPIs;
- chart data;
- chart types;
- Plotly traces/layout;
- colors;
- typography;
- CSS;
- page composition;
- workspace/tab order;
- interaction behaviour;
- reports;
- exports;
- runtime behaviour.

> If a user can visually or functionally distinguish the refactored application from v1.5.2, treat the difference as a regression until proven otherwise.

## Why this programme is different from the abandoned Studio 2.0 programme

The previous programme mixed:

1. architecture refactor;
2. typed contracts;
3. persistence redesign;
4. visualization architecture;
5. new interactions;
6. loading orchestration;
7. design-system changes;
8. analytics enrichment;
9. page migrations.

That made it impossible to isolate regression causes during workspace migration.

This programme deliberately separates **internal structure** from **product evolution**.

There is no "Overview Intelligence", "Investment Risk Intelligence", visualization DSL, interaction framework, or analytics-enrichment phase here.

## Current v1.5.2 evidence

The programme is grounded in the current codebase, not generic architecture advice.

Representative hotspots:

| Current module | Approx. lines | Why it is in scope |
|---|---:|---|
| `pages/operations.py` | 1,691 | four operational tabs + several drawers + forensics + payload actions |
| `analytics/investments_queries.py` | 1,723 | allocation + performance + FX + lots + streaming + detail |
| `analytics/household.py` | 1,593 | multiple household analytical responsibilities |
| `pages/household.py` | 1,478 | income + expense + budget/cashflow page responsibilities |
| `analytics/operations_queries.py` | 1,460 | runs + sources + providers + forensics + payloads |
| `ui/charts_investments.py` | 1,451 | 30+ chart builders spanning several investment concerns |
| `analytics/overview.py` | 1,447 | broad overview service orchestration |
| `pages/investments.py` | 1,427 | multiple investment tabs and tables |
| `pages/tax.py` | 1,365 | overview + breakdown + reconciliation + events |
| `ui/charts.py` | 1,337 | chart infrastructure + general/domain figures |
| `pages/explorer.py` | 1,302 | catalog + guided analytics + saved/SQL presentation |
| `pages/reports.py` | 1,226 | gallery + results + history + export actions |
| `app.py` | 1,220 | profile actions + file picker + shell + toolbar + route composition |
| `reports/exporters.py` | 1,212 | multiple export-format responsibilities |
| `semantic/periods.py` | 1,163 | models + query protocol + resolution + comparison + formatting |
| `state.py` | 1,050 | schema + migrations + four persisted concept families |

See `archaeology-snapshot.md` for detailed evidence.

## Quality baseline reality

Studio v1.5.2 already uses:

- Ruff;
- NumPy pydocstyle + D417;
- Mypy strict;
- Pyright strict;
- Pylint;
- Pytest.

Therefore this programme is **not** "turn on strict typing".

The quality gap is that strict tools currently validate a codebase whose responsibility boundaries are often too broad. Explicit `Any`, suppressions, large modules, and mixed ownership can coexist with green tooling.

The target is **better architecture under the same strict quality tooling**.

## PFETL Core as reference

PFETL Core v12.3.5 is the engineering-quality reference.

Adopt:

- clear package ownership;
- `Owns / Does not own` documentation;
- typed contracts for stable concepts;
- domain-oriented subpackages;
- deliberate public APIs;
- minimal internal `Any`;
- coherent file/folder naming.

Do not blindly copy:

- deep Clean Architecture everywhere;
- mutation-oriented repository patterns for read-only analytics;
- dependency-injection frameworks;
- domain events;
- command buses;
- adapter layers without a concrete problem.

Studio remains a local, single-user, read-only analytical application.

## Core programme invariants

### 1. Golden-master invariant

v1.5.2 is authoritative for product behaviour.

### 2. Core remains financial truth owner

Studio must not reimplement:

- investment accounting;
- tax classification;
- FIFO logic;
- XIRR truth;
- FIRE truth;
- wealth truth;
- reconciliation truth.

### 3. Read-only integration remains intact

Studio continues to read:

- PFETL DuckDB;
- Control Plane SQLite;
- Settings / FinancialRules TOML;
- forensic logs.

Studio does not write to Core-owned artifacts.

### 4. Structural changes are independently reversible

Each domain/workspace migration must be small enough to back out without losing unrelated progress.

### 5. No "while we are here" improvements

A product improvement discovered during refactoring is recorded separately.

It is not implemented inside this programme.

## Planning documents

| Document | Purpose |
|---|---|
| `archaeology-snapshot.md` | code-grounded v1.5.2 technical evidence |
| `module-migration-map.md` | current → target ownership map |
| `regression-contract.md` | exact equivalence rules |
| `engineering-standards.md` | code-quality and architecture rules |
| `target-package-architecture.md` | target ownership model |
| `debt-baseline.md` | typing/suppression/structural debt classification |
| `phases/*.md` | implementation-grade phase specifications |
| `qa/planning-qa-closeout.md` | formal planning QA, resolved findings, residual risks, and implementation-readiness certification |

## 12-phase programme

| Phase | Scope | Primary current targets |
|---|---|---|
| 01 | Regression baseline | all 9 workspaces, charts, analytics, reports, runtime |
| 02 | Target architecture | all 113 source Python files |
| 03 | Quality/debt baseline | Any/cast/ignore/noqa/Pylint/docs/import boundaries |
| 04 | Shared contracts | state JSON shapes, tabular rows, query ports, framework boundaries |
| 05 | Data & Catalog | `catalog.py`, readers, cache/export/data boundaries |
| 06 | Semantic | `periods.py`, datasets, metrics, filters, guided metrics |
| 07 | Analytics | all domains migrated in risk-managed order; largest decompositions are Household, Investments, Operations, and Overview |
| 08 | UI & Charts | `charts.py`, Investments/Wealth/Tax charts, components/theme |
| 09 | Pages | oversized workspace modules and page packages |
| 10 | State/App/Runtime | `state.py`, `app.py`, `context.py`, CLI/server/tray/profile |
| 11 | Reports | `exporters.py`, PPTX, service, registry/templates |
| 12 | Final certification | remove seams, debt delta, full parity, freeze |

## Gates

### Gate A — Foundation, after Phase 04

Must prove:

- v1.5.2 golden master exists;
- target ownership map is complete;
- debt baseline exists;
- minimal contracts are introduced;
- no product change.

### Gate B — Structural Migration, after Phase 09

Must prove:

- Data migrated;
- Semantic migrated;
- Analytics migrated;
- UI/Charts migrated;
- Pages migrated;
- visual/analytical parity remains intact.

### Gate C — Final Certification, Phase 12

Must prove:

- final ownership documented;
- programme-owned typing/suppression debt resolved;
- persistence/runtime/report parity;
- full quality gate;
- full regression matrix;
- no intentional product change.

## Phase implementation contract

Every phase must contain:

1. objective;
2. concrete v1.5.2 archaeology;
3. current files/functions/classes;
4. target ownership;
5. hard invariants;
6. typing implications;
7. migration sequence;
8. tests;
9. acceptance criteria;
10. completion evidence.

No phase is complete because "the code compiles".

A phase is complete when **structure improved and equivalence is proven**.

## Programme stop condition

After Phase 12 / Gate C:

- structural programme closes;
- no analytics/UX work is appended;
- future product improvements require a separate plan;
- Studio can return to maintenance mode.

The programme is successful when the application remains the same product but future maintenance no longer requires navigating large mixed-responsibility modules.
