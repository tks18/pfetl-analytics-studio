# Phase 09 - State Persistence Architecture

Status: **Implementation specification**
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**
Batch: **2 - Platform foundations**
Depends on: **Phase 08**
Primary code ownership: **Studio-owned persistence**
Must preserve: **existing studio.sqlite behaviour and user state**

## 1. Objective

Decompose the current Studio persistence layer into explicit repositories and typed persistence contracts while preserving the existing `studio.sqlite` database, saved state semantics, schema compatibility, and user data.

This phase must make persistence modular without creating a second state system.

## 2. Current-state baseline

The baseline `state.py` owns multiple responsibilities:

- SQLite connection/bootstrap,
- schema initialization/migrations,
- recent profile history,
- pinned profiles,
- user preferences,
- saved views,
- saved reports,
- report-run history,
- serialization/deserialization.

This broad ownership makes the module difficult to evolve and encourages callers to depend on one large state object.

The underlying design is still sound:

- Studio-owned persistence is separate from Core stores,
- Core data remains read-only,
- local SQLite is appropriate for Studio metadata,
- persistence is intentionally local-first.

## 3. Target architecture

Use the Phase 02 target package:

~~~text
persistence/
├── __init__.py
├── database.py
├── migrations.py
├── models.py
└── repositories/
    ├── profiles.py
    ├── preferences.py
    ├── saved_views.py
    ├── report_definitions.py
    └── report_runs.py
~~~

A thin facade may exist if application code benefits from one entry point.

## 4. Persistence ownership

The persistence package owns:

- connection lifecycle,
- schema versioning,
- migrations,
- typed persistence records,
- CRUD for Studio-owned metadata.

It does not own:

- Core data,
- NiceGUI widgets,
- report rendering,
- analytical calculations,
- route/session state that is purely ephemeral.

## 5. Database boundary

Create a typed database/session abstraction for `studio.sqlite`.

Requirements:

- SQLite connection lifecycle centralized,
- transactions explicit,
- row factory behaviour deterministic,
- no repository creates its own ad-hoc connection logic,
- connection errors translated into persistence-specific exceptions.

Do not introduce an ORM unless a strong need emerges. Plain sqlite3 plus typed mapping is preferred.

## 6. Schema versioning

Preserve current schema version semantics.

Move schema setup/migrations into `migrations.py`.

Every migration must be:

- ordered,
- idempotent or protected by schema version,
- tested from the oldest supported version,
- transactional where SQLite allows,
- non-destructive unless explicitly required.

No migration may silently drop user data.

## 7. Repository contracts

### 7.1 ProfilesRepository

Owns:

- recent profiles,
- profile pinning,
- last-opened metadata,
- ordering/history.

Typed methods should express intent, e.g.:

~~~python
list_recent_profiles(...)
save_recent_profile(...)
set_profile_pinned(...)
remove_profile(...)
~~~

Do not expose raw SQL or raw SQLite rows.

### 7.2 PreferencesRepository

Owns user preferences that persist across sessions.

Examples:

- UI preferences,
- report/editor preferences,
- feature toggles if Studio-owned.

It must not become a dumping ground for arbitrary JSON blobs without schema.

### 7.3 SavedViewsRepository

Owns saved analytical views.

Persist only stable serialized contracts.

Saved view schema must record enough versioning/provenance to migrate later.

### 7.4 ReportDefinitionsRepository

Owns custom/saved report definitions.

It stores report configuration, not rendered outputs.

### 7.5 ReportRunsRepository

Owns report execution history and stored run metadata.

It must preserve provenance fields required by report rerun comparison.

## 8. Persistence models

Create typed models for each persisted record.

Use Pydantic where:

- runtime validation matters,
- JSON serialization/deserialization occurs,
- persisted schema evolution needs validation.

Use frozen dataclasses if a record is fully trusted and serialization is trivial.

No public persistence model may use unbounded `dict[str, Any]`.

## 9. JSON payload policy

Any persisted JSON uses the Phase 04 `JsonObject` contract.

If a field has a stable known structure, create a concrete model instead of generic JSON.

## 10. IDs

Use the Phase 04 identifier policy for:

- SavedViewId,
- ReportId,
- ReportRunId,
- ProfileId where appropriate.

Do not invent string IDs ad hoc in individual repositories.

## 11. Transaction policy

Repository methods that perform multi-statement updates must be transactional.

Examples:

- save report definition + update metadata,
- insert report run + associated provenance metadata.

Read-only list/get methods should not open unnecessary write transactions.

## 12. Migration from legacy `state.py`

Migration sequence:

1. characterize current `StudioStateStore` behaviour,
2. extract database/session handling,
3. extract persisted record models,
4. extract profiles repository,
5. extract preferences repository,
6. extract saved views repository,
7. extract report definitions repository,
8. extract report runs repository,
9. implement thin facade if needed,
10. migrate callers,
11. delete obsolete methods from legacy store,
12. remove `state.py` once compatibility imports are unnecessary.

## 13. Compatibility facade

If application code still expects `StudioStateStore`, a facade may temporarily preserve that API.

Rules:

- facade delegates,
- no duplicate SQL,
- no new behaviour added to facade,
- removal owner recorded,
- callers migrate incrementally.

## 14. Failure handling

Define persistence exceptions for:

- database unavailable,
- schema migration failure,
- malformed persisted payload,
- integrity violation.

Do not leak raw sqlite3 exceptions through application/public APIs unless deliberately wrapped.

## 15. Data integrity

Add constraints where already implied by the domain:

- unique IDs,
- required foreign relationships if present,
- unique report names only if current behaviour requires it,
- timestamps stored consistently.

Do not strengthen constraints in a way that invalidates existing valid user data without migration handling.

## 16. Backward compatibility

Existing `studio.sqlite` created by Studio 1.2.4 must open successfully.

The phase must test:

- current schema file,
- migration from prior supported schema version,
- data preserved after migration.

## 17. Concurrency

If Studio can access persistence from multiple async callbacks:

- serialize writes appropriately,
- avoid sharing unsafe sqlite cursors,
- maintain thread-safety assumptions.

Do not introduce connection pooling without evidence it is needed.

## 18. Testing matrix

### Database

- creation from empty state,
- open existing DB,
- schema version detection,
- migration success,
- migration rollback/failure.

### Profiles

- insert/update recent profile,
- pin/unpin,
- ordering,
- remove.

### Preferences

- save/load,
- defaults,
- malformed payload handling.

### Saved views

- save,
- update,
- load,
- delete,
- versioned payload.

### Reports

- definitions CRUD,
- run history,
- provenance persistence,
- malformed record rejection.

### Compatibility

- legacy facade parity,
- 1.2.4 database fixture opens.

## 19. Architecture constraints

- persistence may not import NiceGUI,
- repositories may not import page modules,
- application may depend on repository protocols/facade,
- presentation may not execute SQL against studio.sqlite directly.

## 20. Documentation requirements

Each repository documents:

- owned tables,
- key invariants,
- serialization format,
- transaction behaviour,
- failure modes.

## 21. Performance requirements

Persistence operations must remain lightweight.

No page render should trigger repeated full-table scans of saved state.

Indexes should be added only where query patterns justify them.

## 22. Acceptance criteria

- [ ] persistence package exists;
- [ ] database lifecycle centralized;
- [ ] migrations separated;
- [ ] profiles repository exists;
- [ ] preferences repository exists;
- [ ] saved views repository exists;
- [ ] report definitions repository exists;
- [ ] report runs repository exists;
- [ ] public records are typed;
- [ ] existing studio.sqlite opens;
- [ ] migration tests pass;
- [ ] no user state lost;
- [ ] no direct SQLite access from presentation;
- [ ] no unapproved Any/suppressions introduced;
- [ ] legacy state facade is removed or explicitly temporary;
- [ ] full quality gate passes.

## 23. Completion evidence

Provide:

- before/after persistence tree,
- schema migration matrix,
- repository API summary,
- legacy database migration test,
- state-store caller migration list,
- quality-gate output.

## 24. Non-goals

Do not redesign saved-view UX, report UX, or profile picker UI in this phase.

This phase makes Studio state maintainable without changing what the user experiences.
