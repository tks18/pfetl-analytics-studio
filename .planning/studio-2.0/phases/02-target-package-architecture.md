# Phase 02 — Target Package Architecture

## Objective

Lock the authoritative Studio 2.0 package topology, ownership boundaries and migration destinations before code is moved.

## Dependencies

Phase 01.

## Current-state baseline

The macro architecture is sound, but growth has produced oversized and flat modules:

- `pages/operations.py` ~1,691 lines,
- `analytics/investments_queries.py` ~1,723 lines,
- `analytics/household.py` ~1,593 lines,
- `semantic/metrics.py` ~1,524 lines,
- large barrel exports in `analytics/__init__.py` and `ui/__init__.py`,
- mixed visualization/presentation concerns in `ui/charts.py`,
- state/catalog/application modules with multiple responsibilities.

## Target topology

The implementation must formalize a domain-oriented tree broadly following:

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

This phase must determine the exact final names and ownership.

## Architecture decisions to lock

### Application

Owns session/context transitions, navigation/routing orchestration and application-level coordination.

Does not own NiceGUI widgets, raw SQL or financial calculations.

### Data

Owns read-only external I/O, low-level query sessions, cache primitives and catalog discovery inputs.

### Semantic

Owns metric/dataset/filter/period meaning and legal aggregation metadata.

### Analytics

Owns typed domain query orchestration, analytical projections and DTO assembly.

Each major domain becomes a package. Subpackages are introduced only where the domain has independently evolving capabilities.

### Visualization

Owns framework-independent visual contracts and Plotly figure construction.

It does not own NiceGUI containers.

### Presentation

Owns NiceGUI shell, page composition, components and design-system implementation.

### Persistence

Owns Studio SQLite persistence contracts/repositories.

### Runtime

Owns server/tray/CLI/runtime lifecycle concerns where they are not application-domain concerns.

### Reports

Owns report definitions, rendering orchestration and export adapters while consuming shared analytics/visualization contracts.

## Public API policy

Massive package barrel exports are prohibited.

Each package exposes a curated public API. Internal modules use explicit domain imports rather than a global "everything" namespace.

## Migration map requirement

The phase must produce a current-to-target mapping for every existing source module.

Examples:

- `pages/household.py` -> presentation household workspace modules,
- `ui/charts_investments.py` -> visualization investment domain modules,
- `state.py` -> persistence repositories/facade,
- `data/catalog.py` -> catalog contracts/discovery/compatibility/provenance modules.

No production file may be moved before its destination is listed.

## Cyclic-dependency prevention

The target tree must be validated against the dependency rules from Phase 01. If a proposed package requires circular imports, the contract boundary must be redesigned before implementation.

## Acceptance criteria

- exact package tree is documented,
- each package has an Owns / Does not own contract,
- every current source module has a migration destination,
- public API/export strategy is defined,
- dependency direction can be expressed as architecture tests,
- no production behaviour changes.

## Non-goals

Do not perform the migration itself in this phase. This phase locks destinations and boundaries so later moves are mechanical and reviewable.
