# Phase 04 — Typed Contract Foundation

## Objective

Create the common type vocabulary used by all later refactors so domain migrations do not reinvent contracts or propagate `Any`.

## Dependencies

Phases 01–03.

## Current-state baseline

Dynamic typing currently appears in:

- raw DuckDB/SQLite rows,
- JSON/provenance payloads,
- Plotly figure dictionaries,
- NiceGUI/pystray callbacks,
- chart inputs such as `Sequence[Any]`,
- report table rows and figure specs,
- analytics intermediate dictionaries.

Some uses are legitimate boundaries; others are internal typing debt.

## Target state

Introduce a minimal, reusable set of typed foundations.

## Required contracts

### JSON

Define recursive JSON-safe aliases, for example:

```python
JsonScalar = str | int | float | bool | None
JsonValue = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject = dict[str, JsonValue]
```

Use these for parsed forensic/config/provenance payloads where values are genuinely dynamic JSON.

### Scalar/tabular cells

Define a bounded table-cell union appropriate for DuckDB/SQLite/UI display. Do not use `Any` merely because a column is dynamic.

### Identifiers

Evaluate and introduce strongly typed aliases/NewTypes for identifiers where accidental interchange would be harmful, including candidates such as:

- ProfileId,
- RunId,
- MetricId,
- DatasetId,
- SurfaceId,
- ReportId,
- BlockId.

Do not introduce NewTypes where they add ceremony without safety value.

### Query parameters

Define a supported bound-parameter type union compatible with DuckDB/SQLite query adapters.

### Protocol conventions

Document and implement a standard pattern for structural view contracts used by charts and generic components.

### Result models

Establish rules for immutable dataclass vs Pydantic use.

Pydantic is required when runtime validation/serialization is part of the boundary. Frozen dataclasses are preferred for internal immutable projections.

## Any policy enforcement

After this phase:

- new semantic contracts may not use `Any`,
- new analytics DTOs may not use `Any` except an explicitly documented raw payload field,
- new visualization contracts may not use `Any`,
- page view models may not use `Any`,
- raw integration adapters must narrow/validate before returning into internal layers.

## Suppression policy

Create a small documented allowlist mechanism for third-party limitations. Every allowlisted suppression must include:

- owning adapter/module,
- exact checker/code,
- reason,
- removal condition where known.

## Tests

- type-check all foundation aliases/contracts,
- JSON recursion tests,
- identifier incompatibility/static tests where practical,
- runtime validation tests for any Pydantic boundary model,
- typing-debt audit verifies foundation packages remain clean.

## Acceptance criteria

- reusable type foundation exists,
- JSON no longer requires `dict[str, Any]` in new code,
- query parameters have a bounded type,
- identifier policy is explicit,
- Protocol/dataclass/Pydantic selection rules are explicit,
- new internal `Any` is prohibited by policy and tooling.

## Non-goals

This phase does not retrofit every existing module. Later migrations must adopt these contracts as they touch code.
