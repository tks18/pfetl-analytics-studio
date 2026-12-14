# Phase 04 - Typed Contract Foundation

Status: **Implementation specification**  
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**  
Batch: **1 - Engineering foundations**  
Depends on: **Phase 03**  
Produces contracts consumed by: **Phases 05-48**

## 1. Objective

Create the shared typed contract vocabulary used across data, semantic, analytics, visualization, reports, persistence and presentation.

This phase must make it possible for later migrations to remove `Any` rather than simply moving it around.

## 2. Baseline typing debt

Current Studio contains legitimate dynamic boundaries and avoidable internal dynamic typing.

Examples include:

- chart functions accepting `summary: Any`,
- `Sequence[Any]` for operations/wealth/tax chart inputs,
- `dict[str, Any]` for report figure dictionaries,
- `dict[str, Any]` for parsed payloads,
- raw DB result dictionaries flowing through analytics,
- internal `type: ignore[arg-type]`,
- framework Pyright ignores.

The goal is not "zero dynamic data". The goal is to model dynamic data accurately and quarantine uncertainty.

## 3. Required foundation package

Create a small typed foundation in the location locked by Phase 02.

Recommended logical structure:

```text
contracts/
or
application/contracts/
or
shared/types/
```

Phase 02 decides the exact path.

Do not create a generic dumping ground.

The foundation may contain only genuinely cross-cutting primitives.

## 4. JSON contract

Define recursive JSON types.

Required semantics:

```python
type JsonScalar = str | int | float | bool | None
type JsonValue = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
type JsonObject = dict[str, JsonValue]
```

If Python/tooling limitations make recursive type aliases awkward, use the cleanest supported equivalent.

### Usage

Use for:

- parsed forensic payloads,
- canonical snapshot payloads,
- external metadata that is semantically JSON,
- persisted JSON blobs after validation.

Do not use for arbitrary Python objects.

## 5. Tabular cell contract

Explorer and generic tables need dynamic but bounded cells.

Define a cell type including only supported values.

Candidate:

```python
type TabularScalar = (
    str
    | int
    | float
    | bool
    | date
    | datetime
    | Decimal
    | None
)
```

Adjust to actual DuckDB/SQLite values used by Studio.

Generic table rows may use:

```python
type TabularRow = Mapping[str, TabularScalar]
```

Do not use `dict[str, Any]` merely because column names are dynamic.

## 6. Query parameter contract

Define the exact bound-parameter values accepted by Studio readers.

Candidate:

```python
type QueryScalar = str | int | float | bool | date | datetime | Decimal | None
type QueryParams = Sequence[QueryScalar]
```

Validate against DuckDB and SQLite APIs actually used.

## 7. Identifier policy

Evaluate each candidate identifier and create `NewType` only where semantic interchange is a real risk.

Required review list:

- `ProfileId`,
- `RunId`,
- `MetricId`,
- `DatasetId`,
- `SurfaceId`,
- `ReportId`,
- `BlockId`,
- `SavedViewId`.

### NewType decision rule

Use `NewType` if:

- multiple IDs share the same runtime primitive,
- accidental cross-passing is plausible,
- the ID crosses multiple module boundaries.

Use a plain alias if the identifier is local and unambiguous.

Document the decision for each candidate.

## 8. Money/currency typing

Do not introduce a competing money domain model if Core already outputs normalized numbers.

However, distinguish:

- currency identifier,
- monetary numeric value,
- percentage,
- ratio,

through semantic contracts where this improves safety.

Do not wrap every float in a class merely for aesthetics.

## 9. Result/DTO model selection rules

### 9.1 Pydantic

Use when:

- parsing/validating external or persistence boundary input,
- serialization is part of the contract,
- validation constraints matter.

### 9.2 Frozen dataclass

Use when:

- object is internal,
- immutable,
- already trusted after query mapping,
- no runtime validation is needed.

### 9.3 Protocol

Use when:

- a consumer needs only a structural subset,
- multiple DTO types can satisfy the same visual/component contract,
- runtime inheritance is unnecessary.

### 9.4 TypedDict

Use when:

- a dictionary shape is required by an external API,
- keys are stable and finite,
- creating a class would add no value.

### 9.5 Mapping

Use for read-only dynamic-key collections.

## 10. Protocol rules

Protocols must be consumer-driven.

Bad:

```python
class InvestmentSnapshotLike(Protocol):
    # 40 fields copied from a DTO
```

Good:

```python
class BenchmarkReturnPoint(Protocol):
    date: date
    portfolio_xirr: float | None
    benchmark_xirr: float | None
```

The latter tells the chart exactly what it needs.

## 11. Raw DB row policy

Raw DB rows are allowed only at query adapter boundaries.

Required flow:

```text
driver result
   ->
RawRow / Mapping[str, TabularScalar]
   ->
row mapper
   ->
typed domain DTO
   ->
analytics service
```

A service should not generally expose raw dictionaries.

Exception:

Explorer intentionally exposes arbitrary classified surfaces through generic tabular contracts.

## 12. Nullability policy

Never replace nullable types with non-null types just to simplify UI code.

Examples that must remain nullable where Core permits null:

- XIRR,
- benchmark XIRR,
- tax estimates,
- tax-if-sold,
- foreign exposure,
- incomplete provenance values.

Typed DTOs must preserve these distinctions.

## 13. Unknown vs missing

Where semantically important, differentiate:

- field absent from dynamic payload,
- field present with null,
- field present with zero.

For structured DTOs, use explicit optionality and validation.

## 14. Figure typing strategy boundary

Do not solve Plotly typing completely here. That belongs to Phase 13.

Phase 04 must only provide foundation types used by that work.

Do not introduce a half-baked `FigureSpec` that Phase 13 must replace.

## 15. Framework callback types

Define named callback type aliases only when reused.

Example:

```python
type AsyncVoidHandler = Callable[[], Awaitable[None]]
```

Avoid aliases that simply rename obvious one-off callable signatures.

## 16. Error/result typing

Do not introduce generic Result/Either abstractions across the entire codebase unless a demonstrated need exists.

Existing typed exceptions remain the preferred error mechanism for data/runtime failures.

UI state types may be introduced later in presentation phases.

## 17. Suppression allowlist contract

Create a structured allowlist model.

Each entry must contain:

- path,
- checker,
- code,
- category A/B,
- reason,
- owner,
- removal condition,
- optional upstream issue reference.

Category C is never allowlisted.

## 18. Any budgets by layer

The constitution becomes enforceable through these target budgets.

| Layer | Target |
|---|---|
| semantic contracts | 0 `Any` |
| analytics models | 0, except explicitly raw payload field |
| analytics service public API | 0 |
| visualization contracts | 0 |
| presentation view models | 0 |
| persistence records | 0 |
| report domain models | 0 |
| low-level third-party adapters | minimal, approved |
| Explorer arbitrary table content | typed dynamic scalar, not `Any` |

## 19. Cast policy

A cast requires:

1. local runtime guarantee,
2. no practical type guard alternative,
3. target type narrow and explicit.

If a cast bridges unvalidated external input, replace it with parser/validation logic.

## 20. TypeGuard / narrowing policy

Where repeated runtime narrowing is needed, use typed helper functions or `TypeGuard`/modern narrowing constructs.

Do not repeat unsafe `isinstance` ladders across modules if the domain rule is shared.

## 21. Tests

### Static/type tests

- Mypy passes,
- Pyright passes,
- prohibited `Any` does not appear in new foundation modules,
- identifier misuse examples fail in type-test fixtures where practical.

### Runtime tests

- JSON aliases accept representative nested payloads,
- Pydantic boundary models reject invalid shapes,
- tabular scalar conversion handles supported DB values,
- query parameter serialization preserves expected values.

## 22. Files expected

Exact path follows Phase 02.

Likely artifacts include:

```text
.../contracts/json.py
.../contracts/identifiers.py
.../contracts/tabular.py
.../contracts/query.py
.../contracts/callbacks.py       # only if genuinely shared
.../contracts/__init__.py
.planning/studio-2.0/typing-suppression-allowlist.*
```

Do not centralize domain-specific models here.

## 23. Documentation requirements

Each foundation type must document:

- what it represents,
- where it may be used,
- where it must not be used.

Example: `JsonObject` is not a general escape hatch for arbitrary mappings.

## 24. Acceptance criteria

- [ ] recursive JSON type exists;
- [ ] bounded tabular scalar/row type exists;
- [ ] bounded query-parameter type exists;
- [ ] identifier policy is documented;
- [ ] selected semantic IDs use stronger types where justified;
- [ ] DTO model-selection rules are documented;
- [ ] protocol rules are documented;
- [ ] raw DB row policy is documented;
- [ ] nullability policy is documented;
- [ ] suppression allowlist schema exists;
- [ ] Any budgets by layer are defined;
- [ ] new foundation modules contain no unapproved Any;
- [ ] Mypy strict passes;
- [ ] Pyright strict passes;
- [ ] typing-debt audit recognizes approved entries;
- [ ] no runtime analytical behaviour changes.

## 25. Completion evidence

Provide:

- type inventory,
- identifier decision table,
- sample raw-row -> DTO mapping pattern,
- sample Protocol consumption pattern,
- suppression allowlist example,
- proof that the foundation passes strict checkers.

## 26. Non-goals

Do not retrofit the whole repository in this phase.

The purpose is to ensure every later migration has strong primitives available from day one.
