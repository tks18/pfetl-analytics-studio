# Phase 10 — State, Application Shell & Runtime Refactor

**Allowed intentional product change: NONE.**

## Objective
Clarify ownership in root-level coordination, local state persistence, profile handling, shell/routing, and runtime modules.

## Candidate targets
- app.py;
- context.py;
- state.py;
- profile.py;
- cli.py;
- server.py;
- tray.py;
- resources.py.

## Rules
- Extract only real responsibilities already present.
- Keep application coordination lightweight.
- Do not introduce command buses, mediators, event buses, DI frameworks, or enterprise session infrastructure.
- Preserve local-first and loopback/read-only guarantees.

## Acceptance criteria
- [ ] Root modules have clearer responsibilities.
- [ ] Persistence and application coordination are not mixed unnecessarily.
- [ ] CLI/server/tray lifecycle parity passes.
- [ ] Profile/session/state behaviour matches baseline.
- [ ] No runtime product change.
