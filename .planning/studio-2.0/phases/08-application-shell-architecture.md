# Phase 08 - Application Shell Architecture

Status: **Implementation specification**
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**
Batch: **1 - Engineering foundations**
Depends on: **Phase 07**
Primary code ownership: **application + presentation shell + runtime boundary adaptation**
Must preserve: **routes, profile/session behaviour, context semantics**

## 1. Objective

Split the current application shell into clear application orchestration and presentation-shell responsibilities while preserving Studio's existing routes, profile workflow, session context, compatibility state, and runtime startup behaviour.

After this phase, app.py must become composition/bootstrap rather than a broad owner of routing, dialogs, profile logic, toolbar logic, navigation, and context transitions.

## 2. Baseline

Current app.py is approximately 50 KB / 1,200 lines.

It currently participates in:

- app creation,
- route registration,
- navigation shell,
- top bar,
- profile selection/opening,
- recent profiles,
- profile browser,
- diagnostics,
- analytical toolbar,
- context refresh,
- page mounting,
- shell-level state.

context.py already provides a strong immutable context/session foundation and should be preserved conceptually.

## 3. Target responsibilities

### 3.1 Application package

Owns:

- application context,
- session transitions,
- commands,
- route metadata,
- navigation model,
- profile-open orchestration,
- refresh orchestration.

Must not import NiceGUI.

### 3.2 Presentation shell

Owns:

- NiceGUI shell layout,
- header,
- navigation drawer/sidebar,
- toolbar,
- profile picker/browser UI,
- diagnostics UI,
- route mounting glue.

### 3.3 Runtime

Owns:

- server process,
- health endpoint,
- tray host,
- CLI bootstrap,
- runtime metadata.

Runtime invokes application bootstrap but does not contain financial/domain logic.

## 4. Route contract

Retain the nine stable top-level workspaces:

- Overview,
- Household,
- Wealth,
- Investments,
- Tax,
- FIRE,
- Operations,
- Explorer,
- Reports.

Use actual route IDs/paths from baseline code.

No user-facing route break is allowed in this phase.

## 5. Navigation metadata

Move route metadata into an application-level typed contract.

A route model contains only application/navigation metadata such as:

- ID,
- path,
- label,
- icon token,
- description,
- whether warehouse is required.

It must not contain NiceGUI component instances.

## 6. AppContext preservation

Preserve existing conceptual fields:

- profile,
- run mode,
- selected run,
- analytical run,
- provenance,
- compatibility,
- drift result,
- catalog snapshot,
- period request,
- period context,
- period options,
- filters,
- filter options,
- active tabs,
- sidebar state,
- refresh token.

If exact field names differ, retain current API compatibility or provide explicit migration.

## 7. Context immutability

AppContext remains immutable/frozen.

State transitions create a new context rather than mutating shared state in place.

This prevents hidden cross-page state changes.

## 8. Session manager

The application session manager owns:

- active context,
- transition orchestration,
- cache invalidation when profile/run changes,
- refresh token progression,
- selected period/filter state transitions.

Do not put UI widget references into the session manager.

## 9. Application commands

Define typed operations for actions such as:

- open profile,
- switch profile,
- select analytical run,
- change period,
- apply filters,
- refresh context.

They may remain methods rather than command objects if that is simpler.

The requirement is typed orchestration, not command-pattern ceremony.

## 10. Profile workflow

Separate profile selection/orchestration from profile picker UI.

Application logic decides:

- which profile is active,
- how it is validated,
- how recent-profile persistence is invoked,
- what context transition occurs.

Presentation decides:

- dialog,
- buttons,
- labels,
- visual feedback.

## 11. Recent profiles

Persistence interaction must happen through the persistence/state facade available at this phase.

Because Phase 09 will fully decompose state, use a temporary typed facade where necessary and avoid entangling new UI with the legacy store.

Document the handoff to Phase 09.

## 12. Navigation shell

The shell should be decomposed into explicit components:

~~~text
presentation/shell/
  header.py
  navigation.py
  toolbar.py
  profile_picker.py
  diagnostics.py
~~~

Exact names follow Phase 02.

Each component has one visual responsibility.

## 13. Toolbar responsibilities

The analytical toolbar may expose:

- period selection,
- filters,
- run/profile context,
- refresh action.

It must not execute domain analytical queries.

It emits typed application events/commands.

## 14. Diagnostics UI

Diagnostics presentation may display:

- compatibility,
- drift,
- profile/run state,
- warehouse state.

It consumes typed models.

It must not call catalog internals directly if application context already provides the result.

## 15. Page mounting

A route/page registry maps route ID to page renderer.

Avoid a giant conditional switch if a typed mapping is clearer.

Do not introduce dynamic plugin discovery for nine stable routes.

## 16. NiceGUI boundary

NiceGUI imports are allowed only in presentation/runtime shell code.

Application modules must be importable in a non-GUI test environment.

Add architecture tests for this.

## 17. Async behaviour

Preserve current asynchronous loading/event semantics.

Shell callbacks should:

1. validate/narrow framework event payload,
2. call typed application command,
3. update UI from resulting context/state.

Do not pass raw framework event objects through application services.

## 18. Error handling

Shell-level actions may use a broad top-level exception barrier only to prevent UI crash.

Known failures should be typed before reaching this level.

Profile-open failure must produce explicit user feedback.

## 19. Lock/incompatibility behaviour

Preserve route workspace behaviour:

- profile absent -> profile guidance state,
- warehouse locked -> warehouse-dependent pages paused,
- incompatible schema -> analytical page blocked,
- Operations remains available where applicable.

This phase must not weaken those safety rules.

## 20. Files expected to move/split

Current candidates:

~~~text
app.py
context.py
profile.py
pages/__init__.py
server.py
tray.py
~~~

Target ownership:

~~~text
application/context.py
application/session.py
application/navigation.py
application/routing.py
application/commands.py

presentation/shell/*
presentation/pages/*

runtime/*
~~~

Do not structurally migrate every domain page here.

## 21. app.py end state

If a root app.py remains for compatibility, it should primarily:

- create application dependencies,
- create/mount shell,
- register routes,
- expose bootstrap function.

It should not contain large UI component implementations.

Target size is materially smaller than baseline. Do not chase an arbitrary line number, but a 1,000+ line app.py is not acceptable after this phase.

## 22. Compatibility strategy

Maintain current entrypoints:

- pfetl-studio,
- pfetl-studio-server,
- pfetl-studio-tray.

If import paths change internally, entrypoints remain stable.

## 23. Route state model

Page-level active-tab information remains part of application/session context where cross-render persistence is required.

Purely ephemeral component state stays in presentation.

Do not promote every widget state into global context.

## 24. Dependency injection

Application bootstrap should explicitly construct:

- persistence facade,
- data/catalog services,
- cache/session manager,
- page registry.

Avoid global hidden singletons except where framework constraints genuinely require them.

## 25. Profile validation

Profile-open flow must continue to validate:

- Settings/Rules pair,
- expected store paths,
- compatibility state where applicable,
- active/run context.

Do not weaken validation for convenience.

## 26. Refresh semantics

Define what refresh means:

- re-read active profile context,
- update selected analytical run/provenance as current rules require,
- invalidate profile/run-sensitive caches,
- rebuild period/filter options where necessary,
- increment refresh token.

The UI button must not invent a separate refresh path.

## 27. Page shell states

All pages continue to receive standardized shell-level guards for:

- no profile,
- lock,
- incompatibility.

Later presentation phases may redesign these states visually, but their functional conditions remain.

## 28. Testing matrix

### Application

- context immutable,
- profile transition,
- run transition,
- period transition,
- filter transition,
- refresh/cache invalidation.

### Routing

- all nine routes registered,
- paths stable,
- route metadata valid,
- warehouse-required flags preserved.

### Shell

- profile picker renders,
- navigation renders,
- toolbar renders,
- diagnostics state renders,
- route page mount smoke.

### Failure states

- no profile,
- locked warehouse,
- incompatible catalog,
- invalid profile,
- refresh failure.

### Architecture

- application contains no NiceGUI import,
- presentation contains no direct DB reader import.

## 29. Performance

Shell refactor must not introduce:

- repeated catalog discovery on every widget event,
- duplicate context rebuilds,
- repeated profile reads,
- unnecessary page reloads.

Context refresh frequency should remain equivalent or improve.

## 30. Documentation

Every application/shell package documents ownership.

Public context/session commands document:

- input,
- state transition,
- cache implications,
- exceptions.

## 31. Migration sequence

1. characterize current route/profile/session behaviour,
2. extract navigation/route metadata,
3. extract application commands/session orchestration,
4. extract shell components,
5. reduce root app composition,
6. adapt runtime entrypoints,
7. run route/profile smoke tests,
8. remove obsolete helpers/imports.

## 32. Acceptance criteria

- [x] application package has no NiceGUI dependency;
- [x] shell components are separated by responsibility;
- [x] app root is composition-focused;
- [x] all nine routes preserved;
- [x] route paths stable;
- [x] AppContext remains immutable;
- [x] profile switching behaviour preserved;
- [x] period/filter transitions preserved;
- [x] cache invalidation semantics preserved;
- [x] lock/incompatibility behaviour preserved;
- [x] CLI/server/tray entrypoints still work;
- [x] no direct DB access introduced in presentation;
- [x] no new Any/internal suppression debt;
- [x] full quality gate passes.

## 33. Completion evidence

Provide:

- before/after app dependency diagram,
- resulting application/shell tree,
- route registry snapshot,
- profile/session transition tests,
- architecture audit output,
- line/responsibility reduction summary for app.py.

## 34. Non-goals

Do not:

- redesign visual theme,
- redesign domain page content,
- add new KPIs,
- change chart layouts,
- restructure all page modules,
- rewrite runtime process management beyond needed import/bootstrap adaptation.

This phase creates a clean cockpit frame before the workbench interior is rebuilt.
