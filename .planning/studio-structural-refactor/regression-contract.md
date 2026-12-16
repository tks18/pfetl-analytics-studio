# Regression Contract

## Purpose

This document defines the equivalence contract between v1.5.2 and the refactored codebase.

The structural programme is successful only if internal architecture changes while external behaviour remains stable.

## Golden master

Authoritative baseline: **PFETL Analytics Studio v1.5.2**.

## Preservation dimensions

### 1. Visual parity

Preserve:

- route shell and navigation;
- workspace and tab hierarchy;
- section ordering;
- KPI ordering and formatting;
- chart types;
- trace order;
- colours and semantic colour meaning;
- titles, subtitles, axis labels, legends, annotations, tooltips, and source notes;
- chart dimensions and responsive behaviour;
- table columns, ordering, formatting, and pagination behaviour;
- dialogs, expansions, badges, banners, and empty/error/loading states;
- CSS classes and theme semantics unless relocation is mechanically required.

No phase may intentionally "clean up", modernize, simplify, enrich, or restyle a screen.

### 2. Analytical parity

For equal profile, run, period, and filters, preserve:

- SQL result semantics;
- dataset selection;
- joins;
- aggregations;
- date boundaries;
- null handling;
- comparison period logic;
- KPI values;
- row ordering where user-visible;
- metric status and availability semantics;
- drill record membership.

### 3. Interaction parity

Preserve:

- navigation;
- tab switching;
- filter application;
- reset behaviour;
- saved views;
- drill-down behaviour;
- dialogs;
- downloads;
- profile switching;
- report editing;
- report execution;
- launcher/tray/server lifecycle.

### 4. Report/export parity

Preserve existing:

- templates;
- block ordering;
- data selection;
- formatting rules;
- PDF/PPTX/XLSX/CSV/PNG/SVG behaviour.

Where exported bytes include timestamps, IDs, metadata, or nondeterministic library output, semantic equivalence may replace byte identity.

### 5. Integration parity

Studio remains:

- local-first;
- read-only against PFETL Core outputs;
- independent of importing Core as a runtime dependency;
- compatible with the same v1.5.2 profile/output contract.

## Required regression evidence

The implementation programme should establish and maintain:

- representative workspace screenshots or image baselines;
- deterministic chart-spec/Plotly payload snapshots where practical;
- semantic registry snapshots;
- representative analytics DTO/result snapshots;
- route/workspace inventory;
- report template inventory;
- integration smoke tests;
- full existing test suite.

## Change classification

Any observed difference must be classified before merge:

1. **Structural only** — permitted.
2. **Nondeterministic artifact** — permitted when justified.
3. **Pre-existing defect exposed by refactor** — document; do not fix inside the refactor unless separately approved.
4. **Product change** — reject from this programme.
5. **Regression** — fix before phase completion.

## Absolute rule

"Equivalent enough" is not the programme standard.

When equivalence cannot be proven automatically, preserve the implementation semantics and require focused manual comparison before completion.
