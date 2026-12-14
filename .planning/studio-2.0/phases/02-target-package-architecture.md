# Phase 02 - Target Package Architecture

Status: **Implementation specification**  
Estimated implementation effort: **S | 1-1.5 focused engineering days (FED)**  
Batch: **1 - Engineering foundations**  
Depends on: **Phase 01**  
Produces contracts consumed by: **Phases 03-48**

## 1. Objective

Lock the exact Studio 2.0 package topology, ownership boundaries, public APIs, import direction, migration destinations, and compatibility strategy before production code starts moving.

The output of this phase is the architectural map used by every structural migration phase.

No implementer after this phase should need to decide:

- where a capability belongs,
- whether it is application vs presentation,
- whether chart construction belongs in UI or visualization,
- where Studio SQLite belongs,
- where runtime server/tray code belongs,
- how domain analytics packages are shaped,
- which existing module migrates where.

## 2. Baseline architecture findings

Studio 1.2.4 has sound macro layering but insufficient package granularity.

### 2.1 Major oversized modules

| Module | Approx. lines | Current responsibility pressure |
|---|---:|---|
| `pages/operations.py` | 1,691 | runs, sources, providers, forensics, drawers, formatting, async state |
| `analytics/investments_queries.py` | 1,723 | portfolio header, holdings, allocation, performance, FX, lots, streaming |
| `analytics/household.py` | 1,593 | income, expense, budget, cashflow, transactions, exports |
| `semantic/metrics.py` | 1,524 | metric contracts plus large cross-domain registry |
| `pages/household.py` | 1,478 | income, expense, budget/cashflow presentation |
| `ui/charts_investments.py` | 1,451 | allocation, performance, risk, lots, tax |
| `analytics/overview.py` | 1,447 | query orchestration, KPIs, health, comparison, cards |
| `analytics/operations_queries.py` | 1,460 | runs, warehouse, source, provider, forensic queries |

### 2.2 Large barrel surfaces

`analytics/__init__.py` exports roughly 100+ public names.

`ui/__init__.py` exports roughly 190+ names.

This obscures ownership and increases coupling.

### 2.3 Boundary smear

`ui/charts.py` currently contains both:

- framework-independent Plotly figure building,
- NiceGUI `chart_panel()`.

Reports import chart builders from `ui`, creating an avoidable reports -> UI dependency.

### 2.4 Multipurpose infrastructure

`state.py` manages:

- recent profiles,
- preferences,
- saved views,
- saved reports,
- report runs,
- schema initialization.

`data/catalog.py` manages:

- atlas/contracts,
- discovery,
- compatibility,
- provenance,
- drift.

`app.py` manages:

- routing,
- shell,
- profile workflows,
- navigation,
- toolbar,
- diagnostics,
- application creation.

## 3. Exact target top-level package structure

The implementation must lock this structure unless a specific exception below applies:

```text
src/pfetl_analytics_studio/
├── __init__.py
├── __main__.py
│
├── application/
│   ├── __init__.py
│   ├── context.py
│   ├── session.py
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
│   │   ├── charts.py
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
│
└── runtime/
    ├── __init__.py
    ├── cli.py
    ├── server.py
    ├── tray.py
    └── resources.py
```

## 4. Important architecture constraint

The tree above is a target ownership map, not permission to create every directory immediately.

A package is created when its owning phase migrates code into it.

Do not pre-create dozens of empty folders.

## 5. Domain package standard

Every major analytics domain follows the same conceptual pattern:

```text
domain/
├── __init__.py       # curated public API
├── models.py         # typed DTOs
├── queries.py        # query projections / mapping
├── service.py        # orchestration
└── selectors.py      # optional: domain selection/filter helpers
```

Subpackages are created when the domain has independently evolving capabilities.

Example:

```text
analytics/investments/
├── service.py
├── models.py
├── allocation/
├── performance/
├── risk/
├── lots/
├── realized/
└── evidence/
```

Do not force empty `service.py`/`selectors.py` files where they are unnecessary.

## 6. Presentation page standard

Each top-level workspace becomes a package.

Example:

```text
presentation/pages/investments/
├── __init__.py
├── page.py
├── overview.py
├── performance.py
├── lots.py
├── realized.py
└── evidence.py
```

`page.py` owns:

- route-level composition,
- tab definitions,
- high-level loading orchestration.

Tab modules own:

- section layout,
- component composition,
- event wiring local to the tab.

They do not own:

- SQL,
- metric semantics,
- Plotly trace construction.

## 7. Visualization standard

### 7.1 Framework separation

`visualization/` must not import NiceGUI.

`presentation/components/charts.py` may import NiceGUI and consume typed visualization results.

Reports may import `visualization/` directly.

### 7.2 Generic vs domain-specific

Generic primitives:

```text
build_sankey(...)
build_waterfall(...)
build_quadrant(...)
build_fan_band(...)
```

Domain-specific builders:

```text
build_investment_alpha_trend(...)
build_tax_reconciliation_bridge(...)
```

Domain builders may compose primitives.

## 8. Runtime standard

Move runtime concerns away from analytical application code:

Current:

```text
cli.py
server.py
tray.py
resources.py
```

Target:

```text
runtime/
```

Runtime owns:

- server process start,
- health endpoint wiring,
- tray host,
- CLI entrypoints,
- runtime metadata paths.

Runtime may invoke application bootstrap, but must not own analytical state semantics.

## 9. Persistence standard

Current `state.py` becomes a persistence package.

One physical Studio SQLite database may remain.

Logical responsibilities split into repositories.

No repository may know about NiceGUI widgets.

## 10. Public API policy

### 10.1 Package `__init__.py`

Each `__init__.py` may re-export only stable, high-level contracts.

Example:

```python
from .service import InvestmentAnalytics
from .models import InvestmentPortfolioSnapshot

__all__ = [
    "InvestmentAnalytics",
    "InvestmentPortfolioSnapshot",
]
```

Do not re-export every query helper and chart builder.

### 10.2 Internal imports

Prefer:

```python
from pfetl_analytics_studio.analytics.investments.performance.models import PerformanceHistoryPoint
```

over a global barrel import when code specifically depends on that subdomain.

## 11. Current-to-target migration map

The phase implementation must produce a complete table. At minimum it must contain these baseline mappings.

| Current file | Target responsibility |
|---|---|
| `app.py` | application bootstrap + presentation shell split |
| `context.py` | application context/session |
| `profile.py` | application/profile contract or persistence profile boundary, finalized by ownership |
| `state.py` | persistence/database + repositories |
| `server.py` | runtime/server |
| `tray.py` | runtime/tray |
| `cli.py` | runtime/cli |
| `resources.py` | runtime/resources |
| `data/duckdb_reader.py` | data/duckdb |
| `data/control_plane_reader.py` | data/control_plane |
| `data/log_reader.py` | data/logs |
| `data/cache.py` | data/cache |
| `data/exports.py` | data/exports |
| `data/catalog.py` | data/catalog split |
| `semantic/metrics.py` | semantic/metrics split |
| `semantic/datasets.py` | semantic/datasets split |
| `semantic/periods.py` | semantic/periods split |
| `semantic/filters.py` | semantic/filters split |
| `semantic/guided_metrics.py` | semantic metrics/explorer ownership, explicitly decided |
| `analytics/overview*.py` | analytics/overview |
| `analytics/household*.py` | analytics/household subdomains |
| `analytics/investments*.py` | analytics/investments subdomains |
| `analytics/wealth*.py` | analytics/wealth |
| `analytics/tax*.py` | analytics/tax subdomains |
| `analytics/fire*.py` | analytics/fire |
| `analytics/operations*.py` | analytics/operations subdomains |
| `analytics/explorer*.py` | analytics/explorer |
| `ui/charts.py` | visualization primitives/plotly + presentation chart panel split |
| `ui/charts_diagrams.py` | visualization/primitives |
| `ui/charts_*domain*.py` | visualization/domains |
| `ui/cards.py` | presentation/components/cards |
| `ui/tables.py` | presentation/components/tables |
| `ui/filters.py` | presentation/components/filters |
| `ui/theme.py` | presentation/design_system + visualization plotly color tokens where needed |
| `pages/*.py` | presentation/pages/domain packages |
| `reports/exporters.py` | reports/exporters split |
| `reports/pptx_exporter.py` | reports/exporters/pptx |
| `pages/report_editor_ui.py` | presentation/pages/reports/editor |
| `pages/investments_evidence.py` | presentation/pages/investments/evidence |
| `pages/household_transactions.py` | presentation/pages/household/transactions |

The actual implementation must include all source modules, not only the table above.

## 12. Import-boundary rules

Architecture tests must eventually encode:

```text
data !-> semantic/analytics/visualization/presentation/reports
semantic !-> analytics/presentation/runtime
analytics !-> presentation/runtime
visualization !-> data/persistence/presentation
persistence !-> presentation/visualization
presentation !-> data concrete readers
runtime !-> analytics internals
```

Exceptions must be justified at a contract level.

## 13. Cross-cutting ownership decisions

### 13.1 Formatting

Financial value formatting used by both reports and presentation must not live under presentation-only UI.

Phase 02 must designate a framework-independent location.

Recommended:

```text
visualization/plotly/formatting.py
```

for plot formatting, and a shared presentation-neutral formatting module for generic currency/percentage text if reports also consume it.

Do not retain reports -> `ui.formatting`.

### 13.2 Theme colors

Raw visual color tokens used by Plotly and report rendering must be framework-neutral.

NiceGUI CSS/application theme belongs to presentation.

Split if necessary.

### 13.3 Downloads

HTTP/NiceGUI download triggering belongs to presentation/runtime.

File generation belongs to reports/data export boundaries.

### 13.4 Explorer

Explorer is intentionally more dynamic than domain analytics. It may use typed arbitrary-tabular contracts rather than fixed domain DTOs.

## 14. Circular-dependency prevention

Before accepting the architecture, build a package dependency sketch and validate likely imports.

Known risks to avoid:

- semantic registry importing analytics models,
- reports importing presentation UI,
- visualization importing analytics services instead of DTO contracts,
- application context importing pages,
- persistence importing profile UI,
- runtime importing page modules directly.

## 15. Migration strategy

No big-bang move.

Recommended order:

1. create contracts/public APIs,
2. migrate low-level neutral packages,
3. keep temporary import compatibility where needed,
4. migrate callers domain by domain,
5. remove compatibility exports,
6. tighten architecture tests.

Every temporary compatibility shim must have:

- owner,
- removal phase,
- test proving equivalence.

## 16. File naming policy

Do not create suffix-heavy files such as:

```text
household_budget_cashflow_queries_v2.py
charts_investments_refactored.py
```

Once a capability is inside a scoped package, use concise role names.

## 17. Acceptance evidence

The phase must produce:

1. exact target tree,
2. complete current-to-target migration matrix,
3. dependency-direction matrix,
4. package ownership table,
5. public API policy,
6. compatibility-shim policy,
7. circular-dependency review,
8. mapping of later phases to migration ownership.

## 18. Acceptance criteria

- [x] exact target package tree is locked;
- [x] every current production source module has a destination;
- [x] package ownership is explicit;
- [x] `visualization` is framework-independent;
- [x] NiceGUI-specific chart containers are presentation-only;
- [x] state persistence has a dedicated package boundary;
- [x] runtime lifecycle has a dedicated boundary;
- [x] domain analytics package pattern is defined;
- [x] page package pattern is defined;
- [x] public barrel exports are intentionally small;
- [x] dependency directions are testable;
- [x] circular dependency risks are documented and resolved;
- [x] compatibility shim rules are defined;
- [x] no production code has moved yet;
- [x] no runtime behaviour has changed.

## 19. Non-goals

This phase does not perform the migration.

It locks where everything goes so later phases do not invent architecture while coding.

## 20. Completion evidence

The phase PR/review must include:

- target tree,
- migration matrix,
- import/dependency diagram,
- explicit sign-off that the tree supports all 48 phases,
- confirmation that no current workspace route is lost.
