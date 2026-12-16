# Phase 04 — Shared Contract Foundation

**Allowed intentional product change:** **NONE**  
**Depends on:** Phases 01–03  
**Gate:** Gate A closes after this phase

## 1. Objective

Introduce only the minimal typed contracts needed to make later code movement safer.

The source code already has many strong domain models. This phase is not permission to create a new abstraction layer. It targets repeated weakly typed cross-boundary shapes that already exist in v1.5.2.

## 2. Contract eligibility test

A new shared contract is allowed only when at least one is true:

1. the same conceptual shape crosses two or more packages;
2. an existing protocol exposes `Any` even though the shape is knowable;
3. persisted JSON has a stable schema currently represented as `dict[str, Any]`;
4. an external framework payload must be narrowed before entering internal code;
5. multiple modules independently reinvent the same stable identifier/value vocabulary.

If none applies, keep the existing concrete type.

## 3. Concrete candidates from v1.5.2

### JSON contracts

`state.py` persists structured payloads such as:

- saved-view `query_spec`;
- period override;
- filter override.

Introduce recursive JSON aliases if they accurately represent the persisted format:

```python
JsonScalar = str | int | float | bool | None
JsonValue = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject = dict[str, JsonValue]
```

Do not force dates/Path/Pydantic models directly into JSON aliases; serialize intentionally.

### Tabular contracts

Data readers and semantic query protocols frequently exchange database rows.

Candidate contract:

```python
TabularScalar = str | int | float | bool | date | datetime | bytes | None
TabularRow = Mapping[str, TabularScalar]
MutableTabularRow = dict[str, TabularScalar]
```

Exact scalar union must be derived from current DuckDB/SQLite outputs and tests.

### Query protocol refinement

`CalendarQueryPort` in `semantic/periods.py` currently accepts/returns `Any`-heavy row shapes.

Refine without coupling semantic code to concrete `DuckDBReader`.

### Callback boundaries

NiceGUI event payloads may remain dynamic at the framework edge. If the same payload shape crosses into internal logic, create a narrow adapter or protocol.

Do not create a universal event system.

## 4. Contracts that must NOT be introduced

This phase must not create:

- `FigureSpec`;
- visualization families;
- interaction DSLs;
- query command objects for every SQL call;
- repository interfaces for analytics;
- service interfaces with one implementation;
- generic Result/Response wrappers where existing exceptions/models already work;
- domain events;
- application command bus.

These were sources of unnecessary sophistication in the previous programme.

## 5. Package design

Candidate:

```text
contracts/
├── json.py
├── tabular.py
├── callbacks.py      # only if justified
└── identifiers.py    # only if repeated stable IDs warrant it
```

A one-file `contracts.py` is acceptable if the final contract set is small. Package/file count must follow actual responsibility.

## 6. Migration sequence

For each approved contract:

1. add tests describing allowed values;
2. define contract;
3. adapt one existing boundary;
4. run Mypy/Pyright;
5. run focused behaviour tests;
6. migrate remaining callers;
7. remove redundant local aliases;
8. confirm serialized/runtime values are unchanged.

## 7. Compatibility requirements

The contracts are static/type-level improvements. They must not:

- change Pydantic serialization;
- change SQLite JSON payloads;
- change DuckDB parameter values;
- change return ordering;
- change callback behaviour;
- introduce validation that rejects previously valid v1.5.2 data unless the previous type was already invalid by product contract.

## 8. Tests

Add focused tests for:

- JSON narrowing/serialization if introduced;
- tabular row type narrowing;
- persisted saved-view payload round-trip;
- PeriodResolver using the refined query protocol;
- external callback adapter if one is introduced.

Existing regression suite remains authoritative.

## 9. Documentation

Every shared contract module documents:

`Owns`
- exact cross-boundary shape.

`Does not own`
- business interpretation;
- persistence implementation;
- UI rendering.

## 10. Gate A certification

Gate A requires evidence from Phases 01–04:

- v1.5.2 regression baseline established;
- target architecture finalized;
- debt baseline recorded;
- minimal typed-contract foundation in place;
- full quality gate passes;
- no product-visible difference.

If Gate A fails, Phase 05 does not begin.

## 11. Acceptance criteria

- [ ] Every new contract passes the eligibility test.
- [ ] No speculative architecture introduced.
- [ ] Known internal `Any` is reduced where the shape is stable.
- [ ] External framework dynamism remains localized.
- [ ] Persisted formats are unchanged.
- [ ] Period/query behaviour is unchanged.
- [ ] Full regression suite passes.
- [ ] Gate A report certifies zero intentional product change.
## 12. Completion evidence

Record:

- contracts added and their justified consumers;
- internal `Any` sites removed or narrowed;
- approved external/framework dynamic boundaries;
- serialization compatibility evidence;
- focused contract-test results;
- full quality-gate result;
- Gate A certification path and commit SHA.

