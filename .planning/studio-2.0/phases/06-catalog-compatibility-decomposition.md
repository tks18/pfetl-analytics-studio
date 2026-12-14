# Phase 06 — Catalog & Compatibility Decomposition

## Objective

Decompose the current catalog mega-module into maintainable, typed responsibilities while preserving the authoritative 82-surface compatibility model and all current profile/run provenance behaviour.

## Dependencies

Phases 02, 04 and 05.

## Current-state baseline

`data/catalog.py` currently owns:

- surface-layer enums,
- usage classification,
- `SurfaceSpec`,
- the 82-surface atlas,
- discovered column metadata,
- DuckDB discovery,
- Control Plane discovery,
- row counts,
- compatibility reports,
- run provenance,
- snapshot loading,
- profile drift evaluation.

The behaviour is valuable, but these concerns evolve independently.

## Target package

The exact structure follows Phase 02, but responsibilities must be separated at least conceptually into:

- catalog contracts/models,
- surface atlas,
- discovery,
- compatibility evaluation,
- provenance resolution,
- profile drift comparison.

## Required behaviour preservation

The decomposed system must retain:

- Bronze/Silver/Gold/Meta/Control Plane classification,
- usage categories,
- required-column validation,
- additive unknown-column tolerance,
- unexpected unclassified Gold/Control Plane incompatibility rules,
- warehouse-lock degradation behaviour,
- latest/historical run provenance,
- Settings/FinancialRules snapshots,
- archived snapshot loading,
- drift states:
  - MATCH,
  - UNVERIFIED_DEFAULTS,
  - DRIFTED.

## Typed-contract requirements

- `SurfaceSpec`, catalog entries, compatibility diagnostics and provenance records must be concrete typed models.
- Snapshot payloads use the JSON contracts from Phase 04.
- Discovery adapters may use dynamic metadata internally but must return typed structures.
- No new `Any` in catalog contracts.

## Ownership

The atlas is a contract artifact, not runtime discovery logic.

Compatibility evaluation consumes discovered state plus atlas contracts.

Provenance resolution consumes Control Plane/snapshot readers through typed ports.

No catalog module may import presentation or visualization code.

## Performance

Catalog discovery must remain bounded and must not multiply metadata queries compared with the baseline.

Where row counts/contracts are already fetched in batches, preserve or improve batching.

## Tests

Preserve and expand `test_catalog_compatibility.py` coverage for:

- all 82 surfaces,
- missing required surface,
- missing required column,
- additive unknown column,
- unexpected Gold/CP surface,
- locked warehouse,
- provenance retrieval,
- drift classification,
- malformed/missing snapshot payloads.

## Migration strategy

Create new modules, move contracts first, then move discovery/evaluation/provenance. Keep a temporary compatibility facade only if required to avoid breaking unrelated domains in the same commit.

The facade must be removed by the end of the phase unless an explicit public API is justified.

## Acceptance criteria

- catalog responsibilities are decomposed,
- 82-surface atlas remains authoritative,
- compatibility behaviour is unchanged,
- provenance/drift behaviour is unchanged,
- contracts are strongly typed,
- no presentation dependency exists,
- existing catalog tests pass plus new decomposition tests.

## Non-goals

Do not change the Core surface contract or reinterpret existing compatibility semantics.
