# Phase 08 — Application Shell Architecture

## Objective

Decompose the current application shell into clear application and presentation responsibilities while preserving routing, profile selection, session/context behaviour and server lifecycle.

## Dependencies

Phases 01–07.

## Current-state baseline

`app.py` is approximately 1,200 lines and currently combines several concerns, including:

- application creation,
- route registration,
- navigation drawer,
- top-level header/toolbar,
- profile opening and persistence,
- recent-profile UI,
- profile browser dialog,
- diagnostics UI,
- analytical toolbar,
- context refresh coordination.

`context.py` already provides a strong immutable `AppContext` and session manager.

## Target architecture

### Application layer

Owns:

- session/context orchestration,
- navigation metadata,
- route resolution,
- profile-open workflows,
- refresh transitions,
- application-level commands.

It must not render NiceGUI widgets.

### Presentation shell

Owns:

- app shell,
- header,
- navigation,
- analytical toolbar,
- profile picker/browser UI,
- diagnostics panels,
- route/page mounting.

### Runtime boundary

Server/tray/CLI lifecycle remains outside analytical/application-domain logic.

## Context preservation

Retain the existing immutable context concepts:

- active profile,
- run mode,
- selected/analytical run,
- provenance,
- compatibility,
- drift,
- period context/options,
- filters/options,
- active tabs,
- sidebar state,
- refresh token.

Do not make page modules mutate global state directly.

## Routing

Retain the nine top-level workspaces:

- Overview,
- Household,
- Wealth,
- Investments,
- Tax,
- FIRE,
- Operations,
- Explorer,
- Reports.

Route IDs/URLs remain stable unless the phase explicitly provides redirects/migration support.

## Typed contracts

Application commands/events should use explicit typed models or protocols.

Avoid untyped callback payloads except at the NiceGUI boundary, where they must be narrowed immediately.

## UI/UX preservation

This phase is structural. The current shell should remain functionally equivalent.

Minor cleanup required to support decomposition is allowed, but full design-system changes belong to Phase 16.

## Testing

- route registration,
- route metadata,
- profile-open flow,
- session/context transitions,
- recent-profile integration,
- refresh behaviour,
- compatibility/lock routing behaviour,
- server startup smoke,
- page shell smoke.

## Migration strategy

1. extract application commands/session orchestration,
2. extract shell components,
3. reduce `app.py` to application composition/bootstrap,
4. retain compatibility imports only where needed,
5. remove temporary compatibility shims before phase close where practical.

## Acceptance criteria

- application orchestration no longer depends on NiceGUI,
- shell widgets live in presentation,
- `app.py` is substantially reduced and composition-focused,
- route behaviour is preserved,
- profile/session/context behaviour is preserved,
- no analytics or Core semantics change,
- no new `Any`/suppression debt.

## Non-goals

Do not redesign page-level analytical content, chart layouts or the final visual theme in this phase.
