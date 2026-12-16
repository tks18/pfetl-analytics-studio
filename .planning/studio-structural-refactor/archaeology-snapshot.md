# PFETL Analytics Studio v1.5.2 — Structural Archaeology Snapshot

## Purpose

This document is the evidence base for the Structural Refactor Programme. It records the current implementation shape at tag v1.5.2 before any production refactor is performed.

This programme is not based on an imagined target architecture. It is based on concrete pressure points observed in the current repository.

## Repository baseline

- Product baseline: `v1.5.2`
- Python source files under `src/pfetl_analytics_studio`: 113
- Test Python files: 37
- Primary source groups:
  - `analytics/`
  - `data/`
  - `pages/`
  - `reports/`
  - `semantic/`
  - `ui/`
  - root runtime/application modules
- Nine workspaces:
  - Overview
  - Household
  - Wealth
  - Investments
  - Tax
  - FIRE
  - Operations
  - Explorer
  - Reports
- Semantic dataset specs: 25
- Upstream PFETL Core Gold marts consumed: 22
- v1.5.2 release quality result: Ruff, Ruff Format, Mypy, Pyright, Pylint, and 180/180 Pytest all passing.

## Current architectural shape

```text
src/pfetl_analytics_studio/
├── analytics/
├── data/
├── pages/
├── reports/
│   └── templates/
├── semantic/
├── ui/
│   └── assets/
├── app.py
├── cli.py
├── context.py
├── profile.py
├── resources.py
├── server.py
├── state.py
└── tray.py
```

The top-level conceptual layers are sound. The problem is responsibility concentration inside these broad buckets.

## Source-mass concentration

Approximate source mass observed during archaeology:

| Area | Source files | Approx. size |
|---|---:|---:|
| analytics | 29 | 737 KB |
| pages | 14 | 558 KB |
| ui | 21 | 427 KB |
| reports | 25 | 420 KB |
| root modules | 10 | 148 KB |
| semantic | 6 | 146 KB |
| data | 8 | 101 KB |

The refactor is justified because responsibilities have accreted into a shallow package tree, not because the product lacks abstraction.

## Large-module inventory

Representative high-pressure modules:

| Module | Approx. lines | Current responsibility pressure |
|---|---:|---|
| `pages/operations.py` | 1,691 | runs, warehouse health, sources, providers, failures, forensics, drawers, payload download |
| `analytics/investments_queries.py` | 1,723 | portfolio header, allocation, holdings, performance, FX, lots, streaming, lot detail |
| `analytics/household.py` | 1,593 | income, expense, budget, cashflow service orchestration and DTO assembly |
| `pages/household.py` | 1,478 | income, expense, budget, cashflow tabs and drills |
| `analytics/operations_queries.py` | 1,460 | runs, contracts, sources, artifacts, providers, failures, forensics, payloads |
| `ui/charts_investments.py` | 1,451 | 30+ investment visual builders spanning allocation, performance, tax, lots |
| `analytics/overview.py` | 1,447 | cockpit KPI orchestration, comparison logic, chart series, availability semantics |
| `pages/investments.py` | 1,427 | overview, allocation, performance, holdings, lots presentation |
| `pages/tax.py` | 1,365 | overview, breakdown, reconciliation, events, harvesting |
| `ui/charts.py` | 1,337 | shared chart shell plus general-purpose domain figures and protocols |
| `pages/explorer.py` | 1,302 | catalog, guided analytics, preview, saved views, SQL-related UI |
| `pages/reports.py` | 1,226 | gallery, block rendering, history, preview, run selection, export orchestration |
| `ui/charts_wealth.py` | 1,224 | 16 wealth-specific visual builders |
| `app.py` | 1,220 | profile opening, picker dialogs, navigation, shell, toolbar, route rendering |
| `reports/exporters.py` | 1,212 | PDF, image preparation, table rendering, export checks, history recording |
| `semantic/periods.py` | 1,163 | contracts, calendar access protocol, period resolution, comparison resolution, labels |
| `analytics/overview_queries.py` | 1,171 | overview-specific existence checks, multiple Gold queries, chart query assembly |
| `ui/charts_tax.py` | 1,125 | 22 tax-specific visual builders |
| `state.py` | 1,050 | schema, migrations, saved views, profiles, reports, report runs |
| `pages/fire.py` | 859 | trajectory, sandbox, runway, provenance |
| `analytics/household_budget_cashflow_queries.py` | 871 | rule overlay, budget series, cashflow series, KPI derivation |

This inventory is not itself a mandate to split every file. A split is warranted only where independent responsibilities already exist.

## Application shell archaeology

### `app.py` — 1,220 lines

Key responsibilities currently co-located:

- profile-path normalization;
- profile validation and persistence;
- native TOML file picker;
- in-app TOML browser;
- profile picker UI;
- navigation drawer;
- profile diagnostics dialog;
- shell header;
- analytical toolbar;
- recent-profile rendering;
- overview context cards;
- application creation and route registration.

Key functions include:

- `open_and_persist_profile`
- `list_toml_picker_entries`
- `pick_native_toml_file`
- `list_available_picker_roots`
- `_open_toml_browser_dialog`
- `_render_profile_picker_form`
- `_open_profile_picker_dialog`
- `render_navigation_drawer`
- `_open_profile_diagnostics_dialog`
- `_render_shell_header`
- `_render_analytical_toolbar`
- `_load_recent_profiles`
- `_render_recent_profiles_card`
- `_render_overview_context_cards`
- `create_app`

This is a strong candidate for extraction by already-existing responsibility, not redesign.

### `context.py` — 519 lines

Current contracts:

- `RunSelectionMode`
- `NavRoute`
- `RunOption`
- `AppContext`
- `AppSessionManager`
- `NAV_ROUTES`
- `ROUTES_BY_ID`

The module already has an explicit `Owns / Does not own` contract. It combines immutable context contracts with a stateful session controller. Whether those should remain together or become `application/context.py` + `application/session.py` is a Phase 10 decision grounded in current call sites.

## Persistence archaeology

### `state.py` — 1,050 lines

Current public models and responsibilities:

- `RecentProfileRecord`
- `SavedViewKind`
- `SqlDatasource`
- `SavedViewDefinition`
- `SavedReportRecord`
- `ReportRunRecord`
- `StudioStateStore`
- schema version and migration logic;
- recent/saved profiles;
- saved guided/SQL views;
- custom report definitions;
- report execution history.

Known typing pressure:

- `SavedViewDefinition.query_spec: dict[str, Any] | None`
- `period_override: dict[str, Any] | None`
- `filter_override: dict[str, Any] | None`

These are real persisted shapes and are candidates for explicit JSON contracts or typed serialization models. The programme must not change the SQLite schema or persisted semantics unless necessary for pure compatibility and proven equivalent.

## Data/catalog archaeology

### `data/catalog.py` — approximately 51 KB

The current catalog owns multiple stable concepts:

- surface metadata;
- layer classification;
- compatibility status;
- catalog discovery;
- schema/column inspection;
- required-column checks;
- provenance;
- drift;
- compatibility report construction;
- catalog façade behaviour.

Phase 05 should split only these existing responsibilities.

### Data readers

Current dedicated readers include:

- `duckdb_reader.py`
- `control_plane_reader.py`
- `log_reader.py`
- `exports.py`

These already provide sensible ownership seams. They should not be rewritten merely to create more files.

## Semantic archaeology

### `semantic/periods.py` — 1,163 lines

Current concepts include:

- `PeriodPreset`
- `ComparisonMode`
- `CalendarQueryPort`
- `PeriodRequest`
- `ComparisonPeriod`
- `PeriodCatalogOptions`
- `PeriodContext`
- `PeriodResolver`
- period display helpers;
- comparison display helpers;
- calendar lookup;
- financial-year-aware period resolution.

Important existing typing debt:

`CalendarQueryPort.fetch_one/fetch_all` currently exposes `dict[str, Any]` rows. This is an example where a framework/data boundary can be narrowed without changing semantics.

### `semantic/filters.py` — 414 lines

Already strongly typed:

- `FilterField`
- `FilterOperator`
- `FilterScalar`
- `FilterSpec`
- `FilterSet`
- `FilterChip`
- `FilterCatalogOptions`
- `FilterCatalogResolver`
- `compile_filter_clause`

This module should be preserved unless the target package structure gives a clear ownership improvement.

### `semantic/metrics.py`

Already provides:

- `MetricSpec`
- `MetricRegistry`
- metric aggregation and format semantics;
- validation against `DatasetRegistry`.

The refactor must preserve all metric IDs, expressions, aggregations, allowed dimensions, additive flags, formats, and labels.

## Analytics archaeology

### Overview

`analytics/overview.py` — 1,447 lines  
`analytics/overview_queries.py` — 1,171 lines

Query responsibilities include:

- core monthly fact;
- cashflow efficiency;
- budget variance;
- portfolio dual values;
- FIRE latest;
- tax FY;
- income/expense breakup;
- filtered totals;
- asset-class mix;
- wealth aggregates;
- wealth asset split;
- chart series.

Target decomposition should distinguish query groups from service/DTO assembly while preserving exact SQL and public service results.

### Household

`analytics/household.py` — 1,593 lines

Related query modules:

- `household_queries.py` — income;
- `household_expense_queries.py` — expense;
- `household_budget_cashflow_queries.py` — budget/cashflow;
- `household_transaction_queries.py` — transaction evidence.

The filesystem already reveals domain boundaries. Phase 07 should turn these into an explicit `analytics/household/` package rather than invent new abstractions.

### Investments

`analytics/investments.py` — 870 lines  
`analytics/investments_queries.py` — 1,723 lines  
`analytics/investments_evidence_queries.py` — separate evidence path

`investments_queries.py` currently owns:

- portfolio header;
- holdings;
- allocation;
- instrument detail;
- overview KPI building;
- performance history;
- FX exposure;
- performance KPI building;
- lot closing date;
- lot filter SQL;
- lot summary/KPIs;
- lot row streaming;
- lot row mapping;
- lot detail.

This is the clearest analytics package candidate. Existing responsibilities suggest submodules such as `allocation`, `performance`, `lots`, `evidence`, and shared models/service.

### Operations

`analytics/operations_queries.py` — 1,460 lines

Current responsibilities:

- run history + sync;
- warehouse contracts;
- warehouse row counts;
- operation KPIs;
- source registry;
- artifact events;
- provider requests;
- run failures;
- snapshot payloads;
- structural JSON diff;
- forensic normalization/filtering/tree;
- payload availability;
- payload byte streaming.

These naturally map to runs, sources/artifacts, providers/failures, forensics, and payload access.

### Wealth, Tax, FIRE

These service files are materially smaller:

- `tax.py` ~435 lines;
- `wealth.py` ~390 lines;
- `fire.py` ~219 lines.

They should not be over-decomposed simply to mirror Investments/Household.

## Page/workspace archaeology

### Overview — 619 lines
Functions include:
- KPI formatting/strip;
- attribution bridge;
- money-flow Sankey;
- FIRE gauge;
- health footer;
- body renderer;
- page entry point.

### Household — 1,478 lines
Functions already partition into:
- income;
- expense;
- budget/cashflow;
- transaction delegation.

`household_transactions.py` adds another 775 lines for:
- transaction state;
- row formatting;
- CSV export;
- detail dialog;
- transaction body/tab.

This strongly supports a `presentation/pages/household/` package.

### Investments — 1,427 lines
Responsibilities:
- page/tab shell;
- overview;
- snapshot body;
- KPI grid;
- chart card;
- allocation table;
- holdings table;
- performance;
- segment performance;
- FX table;
- alpha leaderboard;
- lots.

`investments_evidence.py` adds 619 lines for realized/evidence tabs.

### Tax — 1,365 lines
Responsibilities:
- overview shell;
- breakdown;
- reconciliation;
- events/harvesting;
- multi-FY comparison;
- FY parameter card;
- KPI/chart helpers.

### Operations — 1,691 lines
Responsibilities:
- runs;
- warehouse section;
- sources;
- providers;
- failures;
- forensics;
- run/file/failure/event drawers;
- tree conversion.

### Explorer — 1,302 lines
Responsibilities:
- catalog;
- surface preview;
- filters;
- guided analytics;
- guided recipes;
- result rendering;
- saved-view/SQL flow.

### Reports — 1,226 lines
Responsibilities:
- block rendering;
- report-result rendering;
- gallery pagination;
- catalog cards;
- history table;
- guards/header;
- temporary export path;
- initial state;
- run options;
- preview overrides;
- provenance-change banner;
- export invocation;
- page entry point.

## Visualization archaeology

### `ui/charts.py` — 1,337 lines

Contains both chart infrastructure and actual chart builders:

Infrastructure:
- `chart_config`
- `studio_plotly_layout`
- `chart_panel`
- axis tick helpers
- navigation callback

General chart builders:
- net-worth attribution;
- cashflow efficiency;
- deployment flow;
- portfolio return;
- category breakup;
- asset-class mix;
- FIRE trajectory;
- wealth asset split;
- waterfall;
- treemap;
- heatmap.

This suggests separating generic presentation/chart infrastructure from domain figures while preserving function signatures.

### `ui/charts_investments.py` — 1,451 lines

Contains 30+ chart builders across:
- allocation;
- drift;
- P&L;
- risk/return;
- performance;
- benchmark alpha;
- FX;
- concentration;
- lots;
- tax harvesting;
- LTCG maturity;
- gauges.

These responsibilities should become modules inside one Investments chart package, not a new chart abstraction layer.

### `ui/charts_wealth.py` — 1,224 lines
16 wealth chart builders.

### `ui/charts_tax.py` — 1,125 lines
22 tax chart builders.

### `ui/theme.py` — 239 lines
Contains `StudioColor`, `ChartColorRole`, and `apply_studio_theme`. This is already compact and should be preserved unless relocation improves ownership.

## Reports archaeology

### `reports/exporters.py` — 1,212 lines

Contains:
- export prerequisite errors/results;
- filename/sheet sanitization;
- output-path preparation;
- static chart rendering;
- PDF font/style/cell formatting;
- chart export preparation;
- provenance rows;
- PDF table block logic;
- export-run persistence;
- `ReportExporter`.

This is a natural format-specific split candidate, but output semantics must remain unchanged.

### `reports/pptx_exporter.py` — 552 lines

Already separated by format and should remain a clear boundary.

### `reports/service.py` — 632 lines

Owns:
- context overrides;
- provenance comparison;
- filter merging;
- period/provenance resolution;
- report execution orchestration.

### `reports/registry.py` — 246 lines

Already compact; likely retain.

## Current quality configuration

Studio already uses:

- Ruff with NumPy pydocstyle + D417;
- Mypy strict mode;
- Pyright strict mode;
- Pylint;
- Pytest.

Therefore the programme does not introduce strict checking. It improves the architecture that those checkers validate.

## PFETL Core comparison

PFETL Core v12.3.5 is the quality reference, not a tree template.

Core strengths to adopt:

- explicit package ownership;
- `Owns / Does not own` documentation;
- typed contracts;
- Protocol/TypedDict/dataclass/Enum use for stable concepts;
- deep decomposition only where stable responsibilities exist;
- source-code intent visible from directory structure.

Core patterns not automatically applicable to Studio:

- deep Clean Architecture for every path;
- mutation-oriented repository abstraction for read-only queries;
- dependency-injection frameworks;
- domain events;
- complex orchestration abstractions.

## Archaeology conclusion

Studio v1.5.2 is a strong product with strict tooling and a sound conceptual architecture. Its maintainability issue is concentrated responsibility inside a shallow package tree.

The programme therefore targets:

```text
same product
same analytics
same visuals
same behaviour
+
clearer ownership
smaller responsibility units
stronger internal contracts
less structural typing debt
better documentation
```

It does not target a new product architecture.
