# Phase 05 — Data Access Contract Refactor

## Objective

Strengthen the read-only data-access layer into an explicitly typed boundary so all later analytics migrations consume stable query ports and typed adapter results rather than raw database plumbing.

## Dependencies

Phases 01–04.

## Current-state baseline

Studio already has strong read-only foundations:

- `DuckDBReader` uses `read_only=True`,
- `DuckDBSession` provides short-lived consistent access,
- warehouse locking is respected,
- identifiers are validated,
- Control Plane access is isolated,
- errors are typed,
- pages do not directly use database readers.

Current limitations include:

- raw row dictionaries propagate further than ideal,
- query parameter typing is broad,
- multiple analytics modules perform row-shape normalization independently,
- dynamic values are often represented as `dict[str, Any]`,
- query-port interfaces can be narrowed and standardized.

## Target state

The data package exposes small, typed, read-only ports and adapter primitives. Raw database representations are converted or narrowed at the closest practical boundary.

## Required architecture

### DuckDB query port

Define a minimal protocol/interface for analytical reads. It should expose only the operations analytics services require, such as:

- fetch one row,
- fetch all rows,
- bounded dataframe/polars reads where genuinely required,
- streaming/export where appropriate,
- table existence/metadata access where required.

Do not expose connection lifecycle details to analytics services.

### Control Plane query port

Create a similarly minimal typed interface for Control Plane reads.

### Raw row representation

If the DB driver returns dictionary-like dynamic rows, use a bounded row type rather than unqualified `dict[str, Any]`.

Every domain query module must map raw rows into typed DTOs before returning to a service layer unless the capability is intrinsically arbitrary-tabular, such as Explorer.

### Query parameters

Adopt the shared bound-parameter union from Phase 04.

### Session lifecycle

Preserve short-lived read-only sessions and pipeline-lock semantics. No long-lived global DuckDB connection is introduced.

### Error model

Preserve existing typed data-access errors and clarify which layer translates them into user-facing state.

### Exports

Streaming CSV/export capabilities remain in the data/export boundary. Domain pages do not write files directly.

## Migration strategy

This phase updates data contracts and compatibility shims first.

Existing analytics code may temporarily consume adapters that preserve current signatures while later domain phases migrate to the new ports.

Avoid a repository-wide flag day.

## Performance requirements

- no additional database probes merely for typing,
- no new repeated schema discovery,
- session creation overhead must remain bounded,
- existing cache semantics must remain valid.

## Tests

- read-only enforcement,
- warehouse-lock handling,
- identifier validation,
- typed query-parameter acceptance,
- single/all-row behaviour,
- session lifecycle,
- error translation,
- streaming export,
- compatibility shim parity where used.

## Acceptance criteria

- DuckDB and Control Plane access have explicit typed ports,
- query parameter types are bounded,
- raw DB rows are constrained to adapter/query boundaries,
- pages remain unable to open databases directly,
- read-only and lock semantics are unchanged,
- no Core schema changes,
- existing functional behaviour is preserved.

## Non-goals

Do not rewrite domain analytics queries or introduce an ORM. Studio should remain a direct, efficient analytical reader of PFETL outputs.
