# PFETL Analytics Studio 2.0 — Target Package Architecture

Status: **Locked authoritative architecture specification**  
Owner: **Phase 02 — Target Package Architecture**  
Applies to: **Phases 03–48**  
Programme anchor: [README.md](README.md)  
Engineering constitution: [engineering-standards.md](engineering-standards.md)  
Phase specification: [02-target-package-architecture.md](phases/02-target-package-architecture.md)

---

## 1. Purpose and Activation Rule

This document locks the Studio 2.0 package topology, package ownership boundaries, dependency rules, circular-dependency resolutions, cross-cutting ownership decisions, compatibility-shim governance, and the 100%-coverage migration map from Studio 1.2.4 to Studio 2.0.

### 1.1 Incremental Creation Constraint

- This tree is a **target ownership map**, not permission to pre-create empty placeholder directories.
- A package or subpackage is created **only when its owning phase migrates code into it**.
- **Phase 02 moves zero production code** and introduces zero runtime behaviour changes.

---

## 2. Locked Target Package Tree

```text
src/pfetl_analytics_studio/
├── __init__.py
├── __main__.py
│
├── contracts/                     # Phase 04 leaf typed-contract foundation (zero internal deps)
│   ├── __init__.py
│   ├── json.py
│   ├── tabular.py
│   ├── query.py
│   ├── identifiers.py
│   ├── callbacks.py
│   ├── narrowing.py
│   └── allowlist.py
│
├── application/
│   ├── __init__.py
│   ├── context.py
│   ├── session.py
│   ├── profile.py
│   ├── navigation.py
│   ├── routing.py
│   └── commands.py
│
├── data/
│   ├── __init__.py
│   ├── contracts.py
│   ├── errors.py
│   ├── cache/
│   │   ├── __init__.py
│   │   └── query_cache.py
│   ├── duckdb/
│   │   ├── __init__.py
│   │   ├── contracts.py
│   │   ├── reader.py
│   │   └── session.py
│   ├── control_plane/
│   │   ├── __init__.py
│   │   ├── contracts.py
│   │   └── reader.py
│   ├── logs/
│   │   ├── __init__.py
│   │   └── reader.py
│   ├── exports/
│   │   ├── __init__.py
│   │   └── csv.py
│   └── catalog/
│       ├── __init__.py
│       ├── models.py
│       ├── atlas.py
│       ├── discovery.py
│       ├── compatibility.py
│       ├── provenance.py
│       └── drift.py
│
├── semantic/
│   ├── __init__.py
│   ├── formatting.py              # Framework-neutral value formatting shared by visualization & reports
│   ├── datasets/
│   │   ├── __init__.py
│   │   ├── contracts.py
│   │   ├── registry.py
│   │   ├── household.py
│   │   ├── wealth.py
│   │   ├── investments.py
│   │   ├── tax.py
│   │   └── operations.py
│   ├── metrics/
│   │   ├── __init__.py
│   │   ├── contracts.py
│   │   ├── registry.py
│   │   ├── guided.py
│   │   ├── overview.py
│   │   ├── household.py
│   │   ├── wealth.py
│   │   ├── investments.py
│   │   ├── tax.py
│   │   ├── fire.py
│   │   └── operations.py
│   ├── periods/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── presets.py
│   │   ├── resolver.py
│   │   ├── comparisons.py
│   │   └── formatting.py
│   └── filters/
│       ├── __init__.py
│       ├── models.py
│       ├── compiler.py
│       └── catalog.py
│
├── analytics/
│   ├── __init__.py
│   ├── shared/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   └── coercion.py
│   ├── overview/
│   ├── household/
│   │   ├── income/
│   │   ├── expense/
│   │   ├── budget/
│   │   ├── cashflow/
│   │   └── transactions/
│   ├── wealth/
│   ├── investments/
│   │   ├── allocation/
│   │   ├── performance/
│   │   ├── risk/
│   │   ├── lots/
│   │   ├── realized/
│   │   └── evidence/
│   ├── tax/
│   │   ├── position/
│   │   ├── reconciliation/
│   │   └── events/
│   ├── fire/
│   ├── operations/
│   │   ├── runs/
│   │   ├── sources/
│   │   ├── providers/
│   │   └── forensics/
│   └── explorer/
│
├── visualization/
│   ├── __init__.py
│   ├── contracts/
│   │   ├── __init__.py
│   │   ├── figure.py
│   │   ├── tooltip.py
│   │   ├── interaction.py
│   │   └── semantics.py
│   ├── primitives/
│   │   ├── __init__.py
│   │   ├── trend.py
│   │   ├── comparison.py
│   │   ├── hierarchy.py
│   │   ├── flow.py
│   │   ├── attribution.py
│   │   ├── distribution.py
│   │   ├── risk.py
│   │   ├── uncertainty.py
│   │   └── target.py
│   ├── plotly/
│   │   ├── __init__.py
│   │   ├── adapter.py
│   │   ├── layout.py
│   │   ├── tokens.py              # Framework-neutral visual color/typography tokens for Plotly/reports
│   │   └── formatting.py
│   └── domains/
│       ├── overview/
│       ├── household/
│       ├── wealth/
│       ├── investments/
│       ├── tax/
│       ├── fire/
│       ├── operations/
│       └── explorer/
│
├── presentation/
│   ├── __init__.py
│   ├── downloads.py               # NiceGUI/HTTP download trigger helpers
│   ├── shell/
│   │   ├── __init__.py
│   │   ├── header.py
│   │   ├── navigation.py
│   │   ├── toolbar.py
│   │   ├── profile_picker.py
│   │   └── diagnostics.py
│   ├── design_system/
│   │   ├── __init__.py
│   │   ├── theme.py
│   │   ├── tokens.py
│   │   ├── spacing.py
│   │   └── responsive.py
│   ├── components/
│   │   ├── __init__.py
│   │   ├── cards.py
│   │   ├── charts.py              # NiceGUI chart_panel() consuming typed visualization results
│   │   ├── tables.py
│   │   ├── filters.py
│   │   ├── states.py
│   │   └── dialogs.py
│   └── pages/
│       ├── overview/
│       ├── household/
│       ├── wealth/
│       ├── investments/
│       ├── tax/
│       ├── fire/
│       ├── operations/
│       ├── explorer/
│       └── reports/
│
├── persistence/
│   ├── __init__.py
│   ├── database.py
│   ├── migrations.py
│   ├── models.py
│   └── repositories/
│       ├── __init__.py
│       ├── profiles.py
│       ├── preferences.py
│       ├── saved_views.py
│       ├── report_definitions.py
│       └── report_runs.py
│
├── reports/
│   ├── __init__.py
│   ├── models.py
│   ├── registry.py
│   ├── service.py
│   ├── comparison.py
│   ├── editor/
│   ├── templates/
│   └── exporters/
│       ├── __init__.py
│       ├── pdf.py
│       ├── pptx.py
│       ├── xlsx.py
│       └── static.py
│
└── runtime/
    ├── __init__.py
    ├── assets/                    # Static runtime icons/logos (logo.ico, logo.png)
    ├── cli.py
    ├── server.py
    ├── tray.py
    └── resources.py
```

---

## 3. Package Ownership Table

| Package | Owns | Does Not Own |
|---|---|---|
| `contracts/` | Cross-cutting JSON, tabular, query, identifier, callback, narrowing, and allowlist contracts | Domain analytics DTOs, SQL queries, NiceGUI components, or internal Studio imports |
| `application/` | App context, session lifecycle, profile selection contract, route registry, command dispatch, bootstrap wiring | NiceGUI widgets, raw SQL, financial calculations, SQLite schema |
| `data/` | Read-only DuckDB/Control Plane/log query ports & adapters, query cache, catalog discovery/compatibility/drift/provenance, CSV export I/O | Semantic metric meaning, analytics aggregation, NiceGUI, reports |
| `semantic/` | Dataset/metric registries, guided metric contracts, period resolution/comparison, filter compilation, framework-neutral value formatting | Database connection management, NiceGUI, Plotly trace construction |
| `analytics/` | Domain DTOs, query projections, domain orchestration services, shared coercion/null semantics | NiceGUI, Plotly figures, presentation layout, report exporters |
| `visualization/` | Framework-independent figure/tooltip/interaction contracts, chart primitives, Plotly adapter/layout/tokens, domain chart builders | NiceGUI imports, database readers, persistence, application session |
| `presentation/` | NiceGUI shell, design system, reusable UI components (`chart_panel`, cards, tables, states, dialogs), download triggers, thin workspace pages | Raw SQL, financial math, Plotly trace construction, Core mutation |
| `persistence/` | Studio-owned SQLite connection, migrations, persistence models, repositories (profiles, preferences, saved views, report definitions, report runs) | NiceGUI widgets, PFETL Core DuckDB/Control Plane mutation, analytics |
| `reports/` | Report definitions, registry, generation service, run comparison, editor core, domain templates, PDF/PPTX/XLSX/static exporters | NiceGUI widgets, `ui.formatting`, direct Core mutation |
| `runtime/` | CLI entrypoints, NiceGUI/uvicorn server lifecycle, health endpoint wiring, system tray host, bundled runtime assets/resources | Analytical state semantics, page layout, domain queries |

### 3.1 Domain Analytics & Page Package Patterns

Every major analytics domain follows:
```text
analytics/<domain>/
├── __init__.py       # curated public API (primary service + primary models only)
├── models.py         # typed immutable DTOs
├── queries.py        # typed query projections / row mapping
├── service.py        # orchestration
└── selectors.py      # optional domain selection/filter helpers
```
Complex domains (`household/`, `investments/`, `tax/`, `operations/`) decompose into focused subdomain packages rather than multi-thousand-line modules.

Every workspace page becomes a package:
```text
presentation/pages/<workspace>/
├── __init__.py       # curated page entrypoint
├── page.py           # route-level composition, tab definitions, loading orchestration
└── <tab>.py          # section layout, component composition, tab-local event wiring
```

---

## 4. Dependency-Direction Matrix and Import Diagram

```mermaid
flowchart TD
    RT["runtime"] --> APP["application"]
    APP --> PRES["presentation"]
    APP --> AN["analytics"]
    APP --> PERS["persistence"]
    PRES --> AN
    PRES --> VIZ["visualization"]
    AN --> SEM["semantic"]
    AN --> VIZ_C["visualization.contracts"]
    SEM --> DATA["data"]
    REP["reports"] --> AN
    REP --> VIZ
    REP --> SEM
    REP --> PERS
```

### 4.1 Machine-Enforceable Forbidden Import Matrix (Phase 03)

| Source Layer | Forbidden Imports |
|---|---|
| `contracts` | `data`, `semantic`, `analytics`, `visualization`, `presentation`, `persistence`, `reports`, `runtime`, `application`, `nicegui` |
| `data` | `semantic`, `analytics`, `visualization`, `presentation`, `reports`, `nicegui` |
| `semantic` | `analytics`, `presentation`, `runtime`, `nicegui` |
| `analytics` | `presentation`, `runtime`, `reports` exporters, `nicegui` |
| `visualization.contracts` | `nicegui`, `data` readers, `persistence`, `application` |
| `visualization` (all) | `nicegui`, `data` readers, `persistence`, `application` session |
| `presentation` | concrete `data` DuckDB/SQLite readers, `personal_finance_etl` |
| `persistence` | `presentation`, `visualization`, `nicegui` |
| `reports` | `presentation`, `nicegui`, direct Core mutation, independent financial methodology |
| `runtime` | `analytics` internals, `semantic` internals |

---

## 5. Complete Current-to-Target Migration Matrix

Every current production source file under `src/pfetl_analytics_studio/` has an explicit destination and owning migration phase:

### 5.1 Root & Application / Runtime / Persistence Modules

| Current Module | Target Destination | Owning Phase | Notes |
|---|---|---|---|
| `__init__.py` | `pfetl_analytics_studio/__init__.py` | Phase 08 | Package root metadata |
| `__main__.py` | `pfetl_analytics_studio/__main__.py` | Phase 08 | Delegates to `runtime/cli.py` |
| `app.py` | `application/{routing,navigation,commands}.py` + `presentation/shell/*` | Phase 08 | Bootstrap vs shell split |
| `context.py` | `application/{context,session}.py` | Phase 08 | Session & active context |
| `profile.py` | `application/profile.py` + `persistence/repositories/profiles.py` | Phase 08–09 | Active profile contract vs persistence |
| `state.py` | `persistence/{database,migrations,models}.py` + `persistence/repositories/*` | Phase 09 | Split into repositories |
| `cli.py` | `runtime/cli.py` | Phase 08 | CLI entrypoints |
| `server.py` | `runtime/server.py` | Phase 08 | Server lifecycle & health |
| `tray.py` | `runtime/tray.py` | Phase 08 | System tray host |
| `resources.py` | `runtime/resources.py` | Phase 08 | Bundled asset resolution |

### 5.2 Data Layer (`data/`)

| Current Module | Target Destination | Owning Phase | Notes |
|---|---|---|---|
| `data/__init__.py` | `data/__init__.py` | Phase 05 | Curated data contracts/ports |
| `data/errors.py` | `data/errors.py` | Phase 05 | Typed data exceptions |
| `data/duckdb_reader.py` | `data/duckdb/{contracts,reader,session}.py` | Phase 05 | Read-only DuckDB boundary |
| `data/control_plane_reader.py` | `data/control_plane/{contracts,reader}.py` | Phase 05 | Read-only Control Plane boundary |
| `data/log_reader.py` | `data/logs/reader.py` | Phase 05 | Log file reader |
| `data/cache.py` | `data/cache/query_cache.py` | Phase 05 | Run/profile-aware cache |
| `data/exports.py` | `data/exports/csv.py` | Phase 05 | Raw CSV export I/O |
| `data/catalog.py` | `data/catalog/{models,atlas,discovery,compatibility,provenance,drift}.py` | Phase 06 | 6-module decomposition |

### 5.3 Semantic Layer (`semantic/`)

| Current Module | Target Destination | Owning Phase | Notes |
|---|---|---|---|
| `semantic/__init__.py` | `semantic/__init__.py` | Phase 07 | Curated semantic API |
| `semantic/datasets.py` | `semantic/datasets/{contracts,registry,household,wealth,investments,tax,operations}.py` | Phase 07 | Domain dataset split |
| `semantic/metrics.py` | `semantic/metrics/{contracts,registry,overview,household,wealth,investments,tax,fire,operations}.py` | Phase 07 | Domain metric split |
| `semantic/guided_metrics.py` | `semantic/metrics/guided.py` | Phase 07 | Metric contract owned by semantic; consumed by `analytics/explorer` |
| `semantic/periods.py` | `semantic/periods/{models,presets,resolver,comparisons,formatting}.py` | Phase 07 | Period engine split |
| `semantic/filters.py` | `semantic/filters/{models,compiler,catalog}.py` | Phase 07 | Filter compiler split |

### 5.4 Analytics Layer (`analytics/`)

| Current Module | Target Destination | Owning Phase | Notes |
|---|---|---|---|
| `analytics/__init__.py` | `analytics/__init__.py` | Phase 10 | Remove 100+ barrel exports |
| `analytics/overview*.py` (`overview.py`, `overview_models.py`, `overview_queries.py`) | `analytics/overview/{models,queries,service}.py` | Phase 19–21 | Cockpit & attribution |
| `analytics/household*.py` (`household.py`, `household_models.py`, `household_queries.py`, `household_expense_queries.py`, `household_budget_cashflow_queries.py`, `household_transaction_queries.py`) | `analytics/household/{income,expense,budget,cashflow,transactions}/` | Phase 22–27 | Subdomain decomposition |
| `analytics/wealth*.py` (`wealth.py`, `wealth_models.py`, `wealth_queries.py`) | `analytics/wealth/{models,queries,service}.py` | Phase 28–31 | Net worth, allocation, risk |
| `analytics/investments*.py` (`investments.py`, `investments_models.py`, `investments_queries.py`, `investments_evidence_queries.py`) | `analytics/investments/{allocation,performance,risk,lots,realized,evidence}/` | Phase 32–38 | Subdomain decomposition |
| `analytics/tax*.py` (`tax.py`, `tax_models.py`, `tax_queries.py`) | `analytics/tax/{position,reconciliation,events}/` | Phase 39–42 | Tax subdomains |
| `analytics/fire*.py` (`fire.py`, `fire_models.py`, `fire_queries.py`) | `analytics/fire/{models,queries,service}.py` | Phase 43–44 | FIRE & simulation |
| `analytics/operations*.py` (`operations.py`, `operations_models.py`, `operations_queries.py`) | `analytics/operations/{runs,sources,providers,forensics}/` | Phase 45 | Operations subdomains |
| `analytics/explorer*.py` (`explorer.py`, `explorer_models.py`, `explorer_queries.py`) | `analytics/explorer/{models,queries,service}.py` | Phase 46 | Dynamic typed tabular contracts |

### 5.5 UI → Visualization & Presentation Split (`ui/`)

| Current Module | Target Destination | Owning Phase | Notes |
|---|---|---|---|
| `ui/__init__.py` | Eliminated (curated `visualization/__init__.py` + `presentation/components/__init__.py`) | Phase 11–14 | Removes 190+ barrel exports |
| `ui/charts.py` | `visualization/plotly/{adapter,layout}.py` + `presentation/components/charts.py` | Phase 13, 15 | Separates Plotly from NiceGUI `chart_panel()` |
| `ui/charts_diagrams.py` | `visualization/primitives/*` | Phase 14 | Generic chart primitives |
| `ui/charts_income.py`, `ui/charts_expense.py`, `ui/charts_budget_cashflow.py`, `ui/charts_transactions.py` | `visualization/domains/household/` | Phase 22–27 | Household visuals |
| `ui/charts_wealth.py` | `visualization/domains/wealth/` | Phase 28–31 | Wealth visuals |
| `ui/charts_investments.py`, `ui/charts_investments_evidence.py` | `visualization/domains/investments/` | Phase 32–38 | Investments visuals |
| `ui/charts_tax.py` | `visualization/domains/tax/` | Phase 39–42 | Tax visuals |
| `ui/charts_fire.py` | `visualization/domains/fire/` | Phase 43–44 | FIRE visuals |
| `ui/charts_operations.py` | `visualization/domains/operations/` | Phase 45 | Operations visuals |
| `ui/charts_explorer.py` | `visualization/domains/explorer/` | Phase 46 | Explorer visuals |
| `ui/cards.py` | `presentation/components/cards.py` | Phase 15 | Analytical cards |
| `ui/tables.py` | `presentation/components/tables.py` | Phase 15 | Data tables |
| `ui/filters.py` | `presentation/components/filters.py` | Phase 15 | Filter bar components |
| `ui/lot_detail_dialog.py` | `presentation/components/dialogs.py` + `presentation/pages/investments/lots.py` | Phase 15, 36 | Shared dialog primitive + lot detail |
| `ui/theme.py` | `presentation/design_system/{theme,tokens,spacing,responsive}.py` + `visualization/plotly/tokens.py` | Phase 13, 16 | NiceGUI CSS vs neutral plot tokens |
| `ui/formatting.py` | `semantic/formatting.py` + `visualization/plotly/formatting.py` | Phase 13 | Eliminates `reports -> ui.formatting` |
| `ui/downloads.py` | `presentation/downloads.py` | Phase 11 | HTTP/NiceGUI download triggers |
| `ui/assets/logo.ico`, `ui/assets/logo.png` | `runtime/assets/{logo.ico,logo.png}` | Phase 08 | Bundled runtime icons |

### 5.6 Pages (`pages/`)

| Current Module | Target Destination | Owning Phase | Notes |
|---|---|---|---|
| `pages/__init__.py` | `application/navigation.py` + `presentation/pages/__init__.py` | Phase 08, 11 | Route metadata vs page registry |
| `pages/overview.py` | `presentation/pages/overview/` | Phase 19–21 | Route `/` & `/overview` |
| `pages/household.py`, `pages/household_transactions.py` | `presentation/pages/household/` | Phase 22–27 | Route `/household` |
| `pages/wealth.py` | `presentation/pages/wealth/` | Phase 28–31 | Route `/wealth` |
| `pages/investments.py`, `pages/investments_evidence.py` | `presentation/pages/investments/` | Phase 32–38 | Route `/investments` |
| `pages/tax.py` | `presentation/pages/tax/` | Phase 39–42 | Route `/tax` |
| `pages/fire.py` | `presentation/pages/fire/` | Phase 43–44 | Route `/fire` |
| `pages/operations.py` | `presentation/pages/operations/` | Phase 45 | Route `/operations` |
| `pages/explorer.py`, `pages/explorer_views.py` | `presentation/pages/explorer/` | Phase 46 | Route `/explorer` |
| `pages/reports.py`, `pages/report_editor_ui.py` | `presentation/pages/reports/` | Phase 47 | Route `/reports` |

### 5.7 Reports (`reports/`)

| Current Module | Target Destination | Owning Phase | Notes |
|---|---|---|---|
| `reports/__init__.py` | `reports/__init__.py` | Phase 47 | Curated report API |
| `reports/models.py`, `reports/service.py`, `reports/comparison.py` | `reports/{models,service,comparison}.py` | Phase 47 | Core report contracts & service |
| `reports/registry.py`, `reports/registry_core.py` | `reports/registry.py` | Phase 47 | Unified report registry |
| `reports/editor.py` | `reports/editor/` | Phase 47 | Presentation-neutral editor core |
| `reports/exporters.py`, `reports/pptx_exporter.py` | `reports/exporters/{pdf,pptx,xlsx,static}.py` | Phase 47 | Exporter split |
| `reports/templates/*.py` (all 15 templates + `__init__.py`) | `reports/templates/` | Phase 47 | Aligned to visualization contracts |

---

## 6. Cross-Cutting Ownership Decisions

1. **Formatting**: Generic currency, percentage, and compact number formatting lives in `semantic/formatting.py`; Plotly-specific axis/hover formatting lives in `visualization/plotly/formatting.py`. `reports` and `presentation` both consume `semantic/formatting.py` — `reports -> ui.formatting` is eliminated.
2. **Theme Colors**: Raw visual palettes and semantic color tokens used by Plotly and reports live in `visualization/plotly/tokens.py` (framework-neutral). NiceGUI CSS variables, dark/light shell styling, and spacing live in `presentation/design_system/`.
3. **Downloads**: File generation (CSV, PDF, PPTX, XLSX) belongs to `reports/exporters/` or `data/exports/csv.py`; NiceGUI/HTTP download triggering belongs to `presentation/downloads.py` and `runtime/`.
4. **Profile (`profile.py`)**: Active profile resolution and session binding belong to `application/profile.py`; recent-profile SQLite persistence belongs to `persistence/repositories/profiles.py`.
5. **Guided Metrics (`guided_metrics.py`)**: Guided metric definitions belong to `semantic/metrics/guided.py`; Explorer consumes them via `analytics/explorer/`.
6. **Explorer**: Intentionally dynamic; `analytics/explorer/` uses typed arbitrary-tabular contracts (`TabularResult`, `ColumnSchema`) rather than fixed domain DTOs.

---

## 7. Public API & Compatibility-Shim Policy

### 7.1 Curated Public APIs

- Every package `__init__.py` re-exports **only** its primary public service, primary public models, and stable registry contract via an explicit `__all__`.
- Subdomain callers import explicitly from the subdomain module (e.g., `from pfetl_analytics_studio.analytics.investments.performance.models import PerformanceHistoryPoint`).

### 7.2 Compatibility Shims

Temporary import shims are allowed only during incremental migration phases. Every shim **must** record in its module docstring:

- `old_api`: legacy import path,
- `new_api`: target import path,
- `owner_phase`: phase introducing the shim,
- `removal_phase`: phase deleting the shim,
- `parity_test`: test path proving behavioural equivalence.

---

## 8. Circular-Dependency Risk Register

| Risk | Resolution |
|---|---|
| `semantic` registry importing `analytics` models | `semantic` defines pure metadata/contracts; `analytics` imports `semantic`, never the reverse. |
| `reports` importing `presentation` UI (`ui.charts`, `ui.formatting`) | `reports` imports `visualization/` and `semantic/formatting.py` directly; `presentation/components/charts.py` is presentation-only. |
| `visualization` importing `analytics` services | `visualization/contracts/` defines structural `Protocol`s and DTO specs; `visualization` never imports `analytics.*.service`. |
| `application` context importing `pages` | `application/routing.py` defines route contracts; `presentation/pages/` registers renderers at bootstrap composition time. |
| `persistence` importing profile UI | `persistence/repositories/profiles.py` returns typed persistence records; `presentation/shell/profile_picker.py` consumes `application/profile.py`. |
| `runtime` importing page modules directly | `runtime/server.py` calls `application` bootstrap only; `runtime` has zero direct imports from `presentation/pages/`. |

---

## 9. Phase 03–48 Migration Ownership Map

| Phases | Ownership |
|---|---|
| **03** | Quality gate repair, AST doc auditor wiring, architecture import tests, typing-debt gate |
| **04–07** | Typed contracts (`data`, `semantic`), Data access refactor (`data/*`), Catalog split (`data/catalog/*`), Semantic split (`semantic/*`) |
| **08–09** | Application shell (`application/*`, `runtime/*`, `presentation/shell/*`) & Persistence split (`persistence/*`) |
| **10–18** | Analytics package pattern (`analytics/shared/*`), Presentation architecture, Visualization contracts/Plotly/primitives, Components, Design system, Interactions, Query orchestration (**Gate A**) |
| **19–21** | Overview migration & cockpit (`analytics/overview/`, `visualization/domains/overview/`, `presentation/pages/overview/`) |
| **22–27** | Household migration & intelligence (`analytics/household/*`, `visualization/domains/household/`, `presentation/pages/household/`) |
| **28–31** | Wealth migration & intelligence (`analytics/wealth/`, `visualization/domains/wealth/`, `presentation/pages/wealth/`) |
| **32–38** | Investments migration & intelligence (`analytics/investments/*`, `visualization/domains/investments/`, `presentation/pages/investments/`) (**Gate B**) |
| **39–42** | Tax migration & intelligence (`analytics/tax/*`, `visualization/domains/tax/`, `presentation/pages/tax/`) |
| **43–44** | FIRE upgrade (`analytics/fire/`, `visualization/domains/fire/`, `presentation/pages/fire/`) |
| **45** | Operations workbench (`analytics/operations/*`, `visualization/domains/operations/`, `presentation/pages/operations/`) |
| **46** | Explorer workbench (`analytics/explorer/`, `visualization/domains/explorer/`, `presentation/pages/explorer/`) |
| **47** | Reports & export unification (`reports/*`, `presentation/pages/reports/`) (**Gate C**) |
| **48** | Enterprise hardening & final convergence (**Gate D**) |

---

## 10. Workspace Route Preservation & Architecture Sign-Off

All nine existing Studio 1.2.4 workspace routes are preserved 1:1 in `presentation/pages/`:

- `/` and `/overview` → `presentation/pages/overview/`
- `/household` → `presentation/pages/household/`
- `/wealth` → `presentation/pages/wealth/`
- `/investments` → `presentation/pages/investments/`
- `/tax` → `presentation/pages/tax/`
- `/fire` → `presentation/pages/fire/`
- `/operations` → `presentation/pages/operations/`
- `/explorer` → `presentation/pages/explorer/`
- `/reports` → `presentation/pages/reports/`

**Sign-off**: This locked package architecture supports all 48 phases of the Studio 2.0 programme without ad-hoc top-level packages or layer bypasses, and preserves every current workspace route.
