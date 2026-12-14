# Phase 06 - Catalog & Compatibility Decomposition

Status: **Implementation specification**  
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**  
Batch: **1 - Engineering foundations**  
Depends on: **Phase 05**  
Primary code ownership: **data/catalog**  
Must preserve: **82-surface atlas and compatibility semantics**

## 1. Objective

Split the current `data/catalog.py` mega-module into explicit contracts for atlas definition, discovery, compatibility evaluation, provenance resolution, and profile drift.

The result must be easier to maintain while producing the same compatibility decisions for the same Core outputs.

## 2. Current-state responsibilities

The baseline module currently contains approximately:

- storage-layer enums,
- usage-category enums,
- surface specs,
- column metadata,
- discovered catalog entries,
- catalog snapshots,
- compatibility report models,
- provenance models,
- drift models,
- the 82-surface atlas,
- DuckDB discovery,
- Control Plane discovery,
- contract-map loading,
- row-count loading,
- compatibility evaluation,
- latest/historical provenance lookup,
- snapshot payload loading,
- profile drift comparison.

These concerns have different reasons to change and must be separated.

## 3. Required target modules

Use the exact Phase 02 paths.

Required conceptual modules:

```text
data/catalog/
├── __init__.py
├── models.py
├── atlas.py
├── discovery.py
├── compatibility.py
├── provenance.py
└── drift.py
```

Optional:

```text
normalization.py
```

only if repeated parsing/coercion genuinely warrants it.

## 4. `models.py` ownership

Own typed models/enums only.

Expected concepts:

- `SurfaceLayer`,
- `SurfaceUsageCategory`,
- `CompatibilityStatus`,
- `SurfaceSpec`,
- `ColumnInfo`,
- `CatalogEntry`,
- `CatalogSnapshot`,
- `CompatibilityReport`,
- `RunProvenance`,
- `DriftCheckResult`.

No database I/O.

No global atlas construction logic unless a tiny immutable helper belongs with the type.

## 5. `atlas.py` ownership

Own:

- authoritative surface declarations,
- required columns,
- layer classification,
- usage category,
- purpose/grain metadata where currently encoded.

The atlas must remain deterministic and import-time side-effect free.

## 6. Atlas invariants

The authoritative surface count remains:

| Layer | Count |
|---|---:|
| Bronze | 20 |
| Silver | 24 |
| Gold | 22 |
| Meta | 6 |
| Control Plane | 10 |
| **Total** | **82** |

Tests must fail if the declared atlas unintentionally changes count.

A deliberate future Core contract change would require explicit migration, not silent count drift.

## 7. Gold contract preservation

The 22 Gold marts remain classified exactly as in the 1.2.4 compatibility model.

Examples include:

- `core_monthly_fact`,
- `cashflow_efficiency_analytics`,
- `wealth_asset_breakdown`,
- `wealth_fire_analytics`,
- `forecast_budget_variance`,
- `investment_portfolio_summary`,
- `investment_by_isin`,
- segment investment marts,
- `tax_financial_year_summary`,
- `tax_income_breakdown`,
- `tax_reconciliation`,
- `cashflow_activity_summary`.

This phase does not reinterpret their meaning.

## 8. `discovery.py` ownership

Own runtime inspection of stores.

Responsibilities:

- discover DuckDB surfaces,
- discover Control Plane surfaces,
- inspect columns/types,
- hydrate row counts where currently supported,
- load contract metadata needed for compatibility.

It returns typed `CatalogSnapshot` structures.

It does not decide high-level compatibility policy beyond data gathering.

## 9. Discovery port usage

Depend on Phase 05 query/metadata ports.

Do not instantiate database connections ad hoc if typed adapters already exist.

## 10. `compatibility.py` ownership

Own pure or mostly pure comparison of:

```text
expected atlas
vs
discovered snapshot
```

Required preserved rules:

### 10.1 Missing required surface

Result: incompatible.

### 10.2 Missing required column

Result: incompatible.

### 10.3 Additive unknown columns

Result: compatible/tolerated.

### 10.4 Unexpected unclassified Gold or Control Plane surface

Preserve current incompatible behaviour.

### 10.5 Optional/not-used surfaces

Respect `SurfaceUsageCategory` and current classification rules.

### 10.6 Locked warehouse

Do not misclassify lock state as schema incompatibility.

Locked warehouse results in degraded availability while Control Plane/provenance remain usable.

## 11. Compatibility diagnostics

Diagnostics must be structured enough that presentation can render them without parsing English text.

Preferred model:

- code,
- severity/status,
- surface,
- column if relevant,
- human-readable message.

Do not make UI logic search substrings.

If this is a new model, provide compatibility accessors for current code until Phase 08/11 migration.

## 12. `provenance.py` ownership

Own:

- latest run provenance,
- historical run provenance,
- Settings snapshot retrieval,
- FinancialRules snapshot retrieval,
- archived snapshot payload retrieval,
- compressed/fallback behaviour already supported.

Provenance must remain read-only.

## 13. Provenance typed payloads

Parsed snapshot/config payloads use Phase 04 JSON types.

No `dict[str, Any]` in public provenance models.

Raw serialized payload text may remain `str`.

## 14. `drift.py` ownership

Own comparison of active profile configuration against archived run configuration.

Preserve states:

- `MATCH`,
- `UNVERIFIED_DEFAULTS`,
- `DRIFTED`.

The value-equivalence rules currently used for normalized config comparison must remain behaviourally equivalent unless a bug is proven and separately documented.

## 15. Drift comparison details

Preserve handling for:

- scalar equivalence,
- nested mappings,
- defaults,
- absent values,
- normalized paths/strings where current logic supports it.

Add focused unit tests around edge cases before moving code.

## 16. PFETLCatalog facade

The current `PFETLCatalog` may temporarily remain as a compatibility facade if many callers rely on it.

If retained:

- it orchestrates new modules,
- it does not duplicate logic,
- it is thin,
- its removal/retention is explicitly decided.

Preferred long-term API may expose a `CatalogService`/facade if that remains a useful public boundary.

Do not remove a useful facade merely to maximize class count.

## 17. Current caller inventory

Before migration, inventory all uses of:

- `PFETLCatalog`,
- `CatalogSnapshot`,
- `CompatibilityReport`,
- `RunProvenance`,
- `evaluate_profile_drift`,
- `SURFACE_ATLAS`,
- `iter_classified_surfaces`.

Classify callers by:

- application context,
- analytics,
- Explorer,
- Operations,
- Reports,
- tests.

## 18. Public API strategy

Recommended curated exports:

```python
from .models import CatalogSnapshot, CompatibilityReport, RunProvenance
from .service_or_facade import PFETLCatalog
```

Do not re-export every internal atlas helper.

## 19. Performance constraints

Discovery must not become chatty.

Preserve/improve:

- batched contract lookup,
- batched row-count lookup,
- limited metadata scans,
- snapshot reuse inside one context refresh.

No page-level repeated full 82-surface discovery.

## 20. Caching

If catalog discovery is currently context-scoped/cached, preserve that behaviour.

Do not put compatibility results into the analytical query cache if their lifecycle differs.

## 21. Error handling

Differentiate:

- locked warehouse,
- missing warehouse,
- corrupted warehouse,
- missing Control Plane,
- malformed snapshot payload,
- schema incompatibility.

Presentation should not need to infer the category from an exception message.

## 22. Testing matrix

### Atlas

- exactly 82 surfaces,
- layer counts correct,
- all surface IDs unique,
- all required columns non-empty where required,
- usage category valid.

### Discovery

- known fixture DB surfaces discovered,
- column metadata correct,
- Control Plane surfaces discovered,
- row counts hydrated.

### Compatibility

- exact match compatible,
- missing required surface incompatible,
- missing required column incompatible,
- unknown additive column tolerated,
- unexpected Gold surface incompatible,
- unexpected CP surface incompatible,
- lock state degraded not incompatible.

### Provenance

- latest run,
- historical run,
- snapshots,
- missing payload,
- malformed payload,
- fallback source.

### Drift

- match,
- unverified defaults,
- drift,
- nested differences,
- equivalent normalized values.

## 23. File plan

Current:

```text
data/catalog.py
```

Target:

```text
data/catalog/models.py
data/catalog/atlas.py
data/catalog/discovery.py
data/catalog/compatibility.py
data/catalog/provenance.py
data/catalog/drift.py
data/catalog/__init__.py
```

Tests:

```text
tests/data/catalog/
  test_atlas.py
  test_discovery.py
  test_compatibility.py
  test_provenance.py
  test_drift.py
```

Exact test split may adapt to repository conventions.

## 24. Migration sequence

1. lock characterization tests against current behaviour,
2. extract models,
3. extract atlas,
4. extract pure compatibility functions,
5. extract drift logic,
6. extract provenance,
7. extract discovery,
8. wire facade,
9. migrate imports,
10. remove obsolete helpers,
11. run architecture/type/docs gates.

## 25. Acceptance criteria

- [ ] 82-surface atlas unchanged;
- [ ] layer counts unchanged;
- [ ] catalog models separated from discovery;
- [ ] compatibility logic separated from discovery;
- [ ] provenance separated;
- [ ] drift separated;
- [ ] public payloads use typed JSON contracts;
- [ ] compatibility diagnostics are structured or remain safely typed;
- [ ] lock state is not treated as incompatibility;
- [ ] additive-column tolerance preserved;
- [ ] unexpected Gold/CP policy preserved;
- [ ] current callers migrated or supported by thin facade;
- [ ] no public `Any`;
- [ ] catalog tests expanded by responsibility;
- [ ] performance does not regress materially;
- [ ] no Core schema changes.

## 26. Completion evidence

Provide:

- atlas count test output,
- compatibility golden cases,
- drift golden cases,
- before/after module dependency sketch,
- caller migration inventory,
- full quality gate output.

## 27. Non-goals

Do not:

- add new Core surfaces,
- rename Gold marts,
- change semantic metric definitions,
- redesign Explorer UI,
- change compatibility policy because it "feels nicer".

This is a decomposition phase, not a schema-policy redesign.
