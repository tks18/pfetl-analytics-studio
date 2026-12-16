# Target Package Architecture

## Intent

This document defines the initial target ownership map. It is a planning target, not a mandate to create every listed file.

Packages should be created only where current responsibilities justify them.

## Proposed topology

```text
src/pfetl_analytics_studio/
├── contracts/
├── data/
│   ├── duckdb/
│   ├── control_plane/
│   ├── catalog/
│   └── exports/
├── semantic/
│   ├── datasets/
│   ├── metrics/
│   ├── periods/
│   └── filters/
├── analytics/
│   ├── overview/
│   ├── household/
│   ├── wealth/
│   ├── investments/
│   ├── tax/
│   ├── fire/
│   ├── operations/
│   └── explorer/
├── presentation/
│   ├── components/
│   ├── charts/
│   ├── pages/
│   └── shell/
├── persistence/
├── reports/
│   ├── exporters/
│   └── templates/
├── application/
└── runtime/
```

## Ownership

### contracts
Framework-neutral cross-boundary types that are genuinely shared. Does not own business logic.

### data
Read-only access to DuckDB, Control Plane SQLite, forensic logs, catalog discovery, compatibility checks, and streaming/export primitives. Does not own analytical interpretation.

### semantic
Dataset, metric, period, and filter definitions. Does not own page rendering or direct UI state.

### analytics
Domain-specific read models, queries, and analytical services. Core remains the financial truth owner. Analytics does not recalculate upstream finance logic.

### presentation
NiceGUI composition, reusable UI components, chart builders, page/workspace rendering, formatting, and shell presentation.

The refactor may relocate existing `ui/` and `pages/` code into this ownership tree, but must preserve output.

### persistence
Studio-local state persistence only: profiles, saved views, report definitions/runs, preferences where currently applicable.

### reports
Report models, registry, templates, rendering/export orchestration, and format-specific exporters.

### application
Lightweight application coordination: context/session/profile actions and routing coordination where responsibilities already exist.

This is not a command bus or use-case framework.

### runtime
CLI, server, tray, process lifecycle, resources, and packaging/runtime concerns.

## Dependency direction

Preferred high-level direction:

```text
contracts
   ↑
data      semantic
   ↖      ↗
    analytics
       ↑
 application
       ↑
presentation

reports may consume stable analytics/semantic outputs and reuse the existing chart builders required by current report behaviour. This programme does not require a new presentation-neutral chart contract.
runtime composes the application but does not own domain behaviour.
persistence remains independent of NiceGUI and page-rendering details.
```

Exact boundary rules should be derived from existing behaviour during Phase 02 and enforced only where useful.

## Anti-goals

Do not create:

- a visualization DSL;
- generic repositories for read-only analytics;
- adapters where a direct stable dependency is already appropriate;
- domain events;
- mediator/command bus infrastructure;
- plugin systems;
- dependency injection frameworks;
- abstractions whose only consumer is hypothetical future work.

## Architecture success test

The target architecture should reduce module responsibility density and make ownership obvious without increasing conceptual burden for a single maintainer.
