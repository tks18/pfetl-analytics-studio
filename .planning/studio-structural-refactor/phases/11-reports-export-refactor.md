# Phase 11 — Reports & Export Structural Refactor

**Allowed intentional product change: NONE.**

## Objective
Clarify report registry, templates, orchestration, and format-specific export ownership.

## Scope
- report models;
- registry;
- editor/service;
- templates;
- PDF;
- PPTX;
- XLSX;
- CSV;
- PNG/SVG export paths.

## Hard invariants
- same built-in templates;
- same custom report behaviour;
- same block ordering;
- same data selection;
- same formatting;
- same supported formats.

Where exact bytes are nondeterministic, compare semantic/document structure.

## Acceptance criteria
- [ ] Exporters have clear format-specific ownership.
- [ ] Report registry/template behaviour is unchanged.
- [ ] Representative exports are equivalent.
- [ ] No parallel visualization/report architecture is created.
- [ ] No report redesign.
