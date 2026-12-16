# Phase 10 — State, Application Shell & Runtime Refactor

**Programme baseline:** v1.5.2  
**Allowed intentional product change:** **NONE**  
**Depends on:** Gate B / Phase 09

## 1. Objective

Clarify the remaining root-level responsibilities: Studio-owned persistence, application context/session, profile actions, shell composition, CLI/server/tray/runtime.

This phase finishes structural ownership outside analytics/presentation without inventing enterprise orchestration.

## 2. Current modules in scope

- `state.py` — ~1,050 lines
- `app.py` — ~1,220 lines
- `context.py` — ~519 lines
- `profile.py`
- `cli.py`
- `server.py`
- `tray.py`
- `resources.py`

## 3. `state.py` archaeology

Current concepts:

- `RecentProfileRecord`
- `SavedViewKind`
- `SqlDatasource`
- `SavedViewDefinition`
- `SavedReportRecord`
- `ReportRunRecord`
- `StudioStateStore`
- `CURRENT_SCHEMA_VERSION = 5`
- state DB path resolution
- schema/migration management
- recent/saved profiles
- saved views
- report definitions
- report run history

### Candidate target

```text
persistence/
├── database.py
├── migrations.py
├── models.py
├── profiles.py
├── saved_views.py
├── report_definitions.py
├── report_runs.py
└── facade.py
```

Not every file is mandatory. The split must follow current SQL ownership.

### Critical persistence invariant

Do not alter the user’s existing `studio.sqlite` schema or migration semantics merely to make the code prettier.

Existing saved profiles/views/reports/history must continue to load.

## 4. StudioStateStore compatibility

If `StudioStateStore` is used broadly, keep it as a thin façade during migration.

Rules:

- no duplicate SQL;
- delegate to focused repositories;
- preserve method signatures;
- preserve transaction/connection lifetime;
- preserve exceptions/defaults;
- mark façade as compatibility ownership if later removal is desired.

Because Studio is single-user/local, repository classes are justified only where they isolate existing persistence responsibilities. Do not add Unit of Work or ORM abstractions.

## 5. Persisted typing cleanup

Concrete candidates:

`SavedViewDefinition` currently stores:
- `query_spec: dict[str, Any] | None`;
- `period_override: dict[str, Any] | None`;
- `filter_override: dict[str, Any] | None`.

Use Phase 04 JSON contracts or typed serialization models where safe.

Must preserve exact serialized JSON compatibility with existing DB rows.

Malformed persisted data should continue to fail or recover according to existing behaviour, not new policy.

## 6. `context.py` archaeology

Current ownership:

- `RunSelectionMode`;
- `NavRoute`;
- `NAV_ROUTES`;
- `ROUTES_BY_ID`;
- `RunOption`;
- immutable `AppContext`;
- `AppSessionManager`.

Potential target:

```text
application/
├── context.py
├── session.py
├── navigation.py
└── profile_actions.py
```

Only split `session.py` if `AppSessionManager` has a clear independent ownership from immutable context contracts.

## 7. AppContext invariants

Preserve all current fields and meanings:

- profile;
- run mode;
- selected/historical run;
- analytical run/provenance;
- compatibility;
- catalog snapshot;
- drift;
- period request/context/options;
- filters/options;
- active tabs;
- sidebar state;
- refresh token.

Preserve derived properties such as effective run ID, historical inspection run, lock state, incompatibility state, and cache namespace.

## 8. `app.py` archaeology

Current functions span:

### Profile/file selection
- `_strip_quotes`
- `open_and_persist_profile`
- `list_toml_picker_entries`
- `pick_native_toml_file`
- `list_available_picker_roots`
- `_open_toml_browser_dialog`
- `_render_profile_picker_form`
- `_open_profile_picker_dialog`

### Shell/navigation
- `render_navigation_drawer`
- `_render_shell_header`
- `_render_analytical_toolbar`

### Diagnostics/context
- `_open_profile_diagnostics_dialog`
- `_render_overview_context_cards`

### Recent profiles
- `_load_recent_profiles`
- `_render_recent_profiles_card`

### Composition
- `create_app`

### Candidate ownership

```text
application/
├── profile_actions.py
└── ...

presentation/shell/
├── navigation.py
├── toolbar.py
├── profile_picker.py
├── diagnostics.py
└── app.py
```

Do not make `create_app` pass through a new application framework.

## 9. Route metadata

`NAV_ROUTES` descriptions, paths, icons, and warehouse requirements are product behaviour.

Do not rename route IDs or alter path mapping.

## 10. Runtime modules

### CLI
Preserve command-line entrypoints and flags.

### Server
Preserve:
- loopback-only guard;
- auto-port behaviour;
- health endpoint;
- browser/no-browser semantics;
- runtime-file behaviour.

### Tray
Preserve:
- startup/shutdown lifecycle;
- process ownership;
- icon/menu behaviour;
- server launch integration.

### Resources
Preserve packaged resource resolution.

Mechanical relocation is preferred.

## 11. Forbidden architecture

Do not add:

- command bus;
- mediator;
- event bus;
- dependency injection container;
- application service registry;
- generic repository base class;
- transaction/unit-of-work abstraction;
- multi-user session management.

## 12. Tests

Persistence:
- open existing schema;
- migrations;
- profile CRUD;
- saved view CRUD;
- report definition CRUD;
- report-run history;
- starter views;
- JSON round-trip.

Application:
- AppContext properties;
- profile switch;
- run switch;
- period/filter transitions;
- cache invalidation;
- refresh token;
- active tabs.

Shell/runtime:
- route registration;
- picker helpers;
- profile open behaviour;
- server lifecycle;
- health endpoint;
- loopback rejection;
- tray smoke;
- CLI smoke.

## 13. Acceptance criteria

- [ ] Persistence responsibilities are explicit and schema-compatible.
- [ ] Existing Studio state DB remains readable.
- [ ] AppContext semantics are unchanged.
- [ ] Session/cache transition semantics are unchanged.
- [ ] `app.py` responsibility concentration is materially reduced.
- [ ] Route metadata is unchanged.
- [ ] CLI/server/tray behaviour is unchanged.
- [ ] No enterprise orchestration framework introduced.
- [ ] Full regression suite passes.
## 14. Completion evidence

Record:

- final persistence/application/runtime package tree;
- `studio.sqlite` compatibility result against an existing baseline database fixture;
- AppContext/session transition parity result;
- route metadata comparison;
- CLI/server/tray/profile smoke results;
- persistence typing-debt delta;
- compatibility façade decisions;
- full quality-gate result;
- implementation commit SHA.

