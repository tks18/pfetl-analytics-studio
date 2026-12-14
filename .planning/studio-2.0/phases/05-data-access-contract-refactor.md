# Phase 05 - Data Access Contract Refactor

Status: **Implementation specification**  
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**  
Batch: **1 - Engineering foundations**  
Depends on: **Phase 04**  
Primary code ownership: **data layer**  
Must preserve: **read-only semantics, lock safety, current query behaviour**

## 1. Objective

Refactor Studio's low-level data access into explicit, strongly typed, narrowly scoped read contracts that later analytics services can depend on without importing concrete database readers or propagating raw dynamic rows.

The target is not an ORM and not a new data platform. It is a disciplined adapter boundary around the stores Core already produces.

## 2. Current-state baseline

Studio 1.2.4 already has strong data foundations:

- DuckDB opened read-only,
- pipeline-lock awareness,
- typed data-access exceptions,
- identifier validation,
- short-lived `DuckDBSession`,
- Control Plane SQLite isolation,
- CSV streaming/export helpers,
- cache primitives.

Current weaknesses:

- reader APIs expose broad row/dataframe shapes,
- query parameter typing is not centrally bounded,
- row normalization happens independently in domain query modules,
- some raw dictionaries travel beyond the lowest possible boundary,
- concrete readers can become de facto dependencies instead of protocols,
- catalog/period/query services each rely on overlapping subsets of reader behaviour.

## 3. Architectural target

The data layer must expose:

```text
contracts
   |
   +--> DuckDBQueryPort
   +--> ControlPlaneQueryPort
   +--> optional metadata/export ports

concrete adapters
   |
   +--> DuckDBReader / DuckDBSession implementation
   +--> ControlPlaneReader implementation
   +--> Log reader implementation
```

Higher layers depend on ports, not concrete classes.

## 4. DuckDB query port

Define the smallest stable operations required by analytics.

Candidate contract:

```python
class DuckDBQueryPort(Protocol):
    def fetch_one(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> TabularRow | None: ...

    def fetch_all(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> tuple[TabularRow, ...]: ...

    def table_exists(self, qualified_name: str) -> bool: ...
```

Do not copy this example blindly. Implementation must inspect actual current call sites and include only operations genuinely needed.

If dataframe/polars access is required, define a separate capability rather than bloating the primary port.

## 5. Session contract

Where a service needs multiple reads from one consistent short-lived connection, use an explicit session port.

Requirements:

- read-only,
- context-managed lifecycle,
- no global mutable singleton connection,
- no connection object exposed to pages,
- no write SQL accepted.

## 6. Write protection

Read-only protection must exist at multiple levels:

1. DuckDB opened with `read_only=True`,
2. no write method exists on the public port,
3. optional defensive SQL guard where already implemented,
4. architecture tests prevent direct DB use in presentation.

Do not depend on convention alone.

## 7. Pipeline lock behaviour

Preserve current behaviour:

- if `pipeline.lock` is active, warehouse reads are blocked/degraded,
- Control Plane/provenance operations may remain available,
- the raised/returned state is typed and distinguishable from corruption/missing DB.

No phase may silently bypass the lock for "fast" visuals.

## 8. Identifier safety

Keep strict identifier validation for any dynamic table/column selection.

Parameter binding handles values.

Identifier interpolation is allowed only after validation.

Required tests:

- valid identifiers,
- quoted/invalid injection-like identifiers rejected,
- qualified names handled only through explicit validated logic.

## 9. Query parameter typing

Use Phase 04 `QueryScalar`/`QueryParams`.

No public reader API accepts:

```python
list[Any]
tuple[Any, ...]
```

unless a third-party API forces this inside the adapter implementation.

## 10. Raw row representation

### 10.1 Internal driver result

The concrete adapter may receive driver-specific row objects.

Immediately convert them to:

```text
Mapping[str, TabularScalar]
```

or another approved bounded row contract.

### 10.2 Domain boundary

Domain query modules map those rows into domain DTOs.

Example:

```text
DuckDB row
 -> PortfolioHeaderRow mapper
 -> PortfolioHeaderSnapshot
 -> InvestmentAnalytics
```

Do not return generic DB rows from public analytics services.

## 11. Type conversion helpers

Create only minimal shared coercion utilities that are truly data-boundary concerns.

Examples:

- DB date/datetime normalization,
- numeric null/NaN normalization,
- text normalization.

Do not move domain semantics here.

For example, "is this tax estimate complete?" is not data coercion.

## 12. Control Plane port

Define a separate contract because its semantics differ from warehouse reads.

Candidate capabilities:

- fetch one,
- fetch all,
- table exists,
- export bounded data where currently supported.

Do not pretend DuckDB and SQLite are interchangeable if their behaviour differs.

## 13. Log reader boundary

Archived/file-system log reading remains a data responsibility.

Typed outputs must include:

- source kind,
- text/records,
- truncation/availability state,
- errors/warnings where applicable.

Do not expose arbitrary file handles upward.

## 14. Export boundary

CSV/file export helpers remain low-level.

Separate:

```text
data extraction/streaming
```

from:

```text
UI download triggering
```

The former belongs to data/report adapters.

The latter belongs to presentation/runtime.

## 15. Cache interaction

Do not merge query cache into reader responsibilities.

Reader:

- executes reads.

Cache:

- stores/reuses analytical results keyed by profile/run/query semantics.

Keep those responsibilities separate.

## 16. Error model

Preserve or formalize these states:

- database missing,
- database corrupted/unreadable,
- warehouse locked,
- read-only violation,
- Control Plane unavailable,
- invalid identifier.

Reader exceptions must remain technical/domain-neutral.

Presentation converts them later into UX states.

## 17. Concrete file migration

Expected target mapping, adjusted to Phase 02 exact tree:

```text
data/duckdb_reader.py
  -> data/duckdb/contracts.py
  -> data/duckdb/reader.py
  -> data/duckdb/session.py

data/control_plane_reader.py
  -> data/control_plane/contracts.py
  -> data/control_plane/reader.py

data/log_reader.py
  -> data/logs/reader.py

data/exports.py
  -> data/exports/csv.py

data/cache.py
  -> data/cache/query_cache.py

data/errors.py
  -> data/errors.py or data/contracts/errors.py
```

Do not move `catalog.py` here beyond import adaptation. Catalog decomposition belongs to Phase 06.

## 18. Compatibility strategy

Because many analytics modules currently import reader classes, introduce temporary compatibility exports if required.

Rules:

- compatibility alias must point to the new implementation,
- no duplicate implementation,
- deprecation/removal owner recorded,
- compatibility barrel removed once domain migration completes.

## 19. Query-call inventory

Before changing the API, produce an inventory of all usages of:

- `DuckDBReader`,
- `DuckDBSession`,
- `ControlPlaneReader`,
- `fetch_one`,
- `fetch_all`,
- dataframe readers,
- export methods,
- table-existence checks.

Classify each by consumer package.

This inventory drives the final port surface.

## 20. Performance constraints

The refactor must not:

- add extra schema queries per analytical call,
- reconnect repeatedly inside one known multi-query snapshot when a session exists,
- materialize large datasets unnecessarily,
- replace streaming exports with in-memory loads.

Benchmark representative current operations before/after where practical.

## 21. Testing matrix

### DuckDB

- read-only open,
- missing DB,
- corrupt DB,
- lock active,
- fetch one,
- fetch all,
- parameters,
- session reuse,
- identifier validation.

### Control Plane

- available DB,
- unavailable DB,
- typed rows,
- parameter binding,
- export behaviour.

### Contracts

- fake query port can satisfy analytics tests,
- concrete reader satisfies port structurally,
- no `Any` in public signatures.

### Security

- write attempt blocked,
- invalid dynamic identifier rejected,
- path handling remains profile-scoped.

## 22. Architecture tests

After migration:

- presentation cannot import `data.duckdb.reader`,
- analytics may depend on `DuckDBQueryPort`,
- semantic period resolver may depend only on the minimal calendar/query protocol it needs,
- visualization cannot import any reader.

## 23. Documentation requirements

Every port documents:

- expected store,
- read-only guarantee,
- row/value types,
- error behaviour,
- lifecycle semantics.

Every adapter documents:

- what concrete library it wraps,
- any third-party typing limitations.

## 24. Acceptance criteria

- [ ] query-call inventory completed;
- [ ] minimal DuckDB query port exists;
- [ ] minimal Control Plane query port exists;
- [ ] session contract is explicit;
- [ ] query parameters use bounded shared types;
- [ ] public data signatures contain no unapproved Any;
- [ ] raw driver rows are normalized at adapter boundary;
- [ ] read-only behaviour unchanged;
- [ ] pipeline-lock behaviour unchanged;
- [ ] identifier validation preserved;
- [ ] technical error taxonomy preserved or improved;
- [ ] exports remain streaming where applicable;
- [ ] no page gains direct DB access;
- [ ] architecture tests cover reader boundaries;
- [ ] representative data tests pass;
- [ ] no Core schema changes.

## 25. Completion evidence

Provide:

- query-call inventory,
- final port signatures,
- before/after dependency sketch,
- compatibility-shim list,
- read-only test output,
- lock-safety test output,
- type-check evidence.

## 26. Non-goals

Do not:

- introduce SQLAlchemy,
- introduce an ORM,
- rewrite all domain SQL,
- alter analytical semantics,
- change Core stores.

This phase creates a cleaner pipe, not a different water supply.
