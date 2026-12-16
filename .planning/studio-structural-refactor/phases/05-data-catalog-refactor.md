# Phase 05 — Data & Catalog Structural Refactor

**Allowed intentional product change: NONE.**

## Objective
Decompose read-only data access and catalog responsibilities without altering query or compatibility semantics.

## Primary targets
- data/catalog.py
- duckdb_reader.py
- control_plane_reader.py
- log_reader.py
- exports.py where responsibility boundaries justify splitting.

## Expected ownership candidates
- catalog models;
- surface definitions;
- discovery;
- compatibility;
- provenance/drift;
- façade;
- DuckDB access;
- Control Plane access;
- log access;
- export/streaming primitives.

## Hard invariants
- Same SQL.
- Same read-only behaviour.
- Same lock handling.
- Same compatibility diagnostics.
- Same catalog surfaces.
- Same returned values/order/null semantics.

## Acceptance criteria
- [ ] Catalog responsibilities are clearly separated.
- [ ] Data readers preserve public behaviour.
- [ ] Compatibility/catalog golden snapshots match baseline.
- [ ] No direct analytical logic moves into data.
- [ ] No product-visible regression.
