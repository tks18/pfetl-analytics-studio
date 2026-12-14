# Phase 46 - Explorer Workbench Upgrade

Status: **Implementation specification**
Estimated implementation effort: **XL | 3.5-5 focused engineering days (FED)**
Batch: **5 - Specialist workbenches**
Depends on: **Phase 45**
Primary code ownership: **analytics/explorer + presentation/pages/explorer + visualization/domains/explorer**
Change type: **structural refactor + dynamic analytical UX upgrade**
Must preserve: **Catalog, Surface Inspector, Guided Analytics, Saved Views, read-only SQL, lineage and exports**

## 1. Objective

Refactor Explorer into a robust dynamic data workbench without forcing arbitrary PFETL tables into fake static financial DTOs.

Explorer is intentionally different from domain workspaces.

Its job is to let the user safely inspect and analyze the full PFETL surface atlas while still benefiting from:

- typed query requests
- bounded dynamic rows
- semantic metrics
- lineage
- saved views
- deterministic chart recommendations
- read-only SQL

## 2. Current-state baseline

Explorer 1.2.4 already provides:

- 82-surface catalog
- compatibility/coverage summary
- layer and usage classification
- surface previews
- column metadata
- column filters/sorts
- guided whitelisted analytics
- guided recipes
- deterministic chart recommendation
- saved views
- read-only SQL
- catalog lineage sunburst
- catalog lineage Sankey
- CSV/export paths

Current models include:

- CatalogFilter
- CatalogCoverageSummary
- CatalogBrowseResult
- SurfaceColumnFilter
- TablePreviewResult
- GuidedSortSpec
- ChartRecommendation
- ChartSuggestion
- GuidedQuery
- GuidedQueryResult
- SqlQueryRequest
- SqlQueryResult

## 3. Current structural issues

Current files include:

- analytics/explorer.py
- analytics/explorer_models.py
- analytics/explorer_queries.py
- pages/explorer.py
- pages/explorer_views.py
- ui/charts_explorer.py

Known debt:

- Explorer page is large and handles multiple product modes.
- Dynamic row typing uses Mapping[str, Any] / list[Any].
- chart recommendation/rendering uses dynamic metric values.
- Saved View/SQL UI is split into adjacent legacy modules.
- Explorer-specific cache exists separately and must align with Phase-18 orchestration rules.
- current chart builder still exposes raw Plotly dictionaries.

## 4. Target analytics structure

~~~text
analytics/explorer/
├── __init__.py
├── models.py
├── service.py
├── catalog/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── guided/
│   ├── models.py
│   ├── compiler.py
│   ├── recommender.py
│   └── service.py
├── saved/
│   ├── models.py
│   └── service.py
└── sql/
    ├── models.py
    ├── validator.py
    └── service.py
~~~

## 5. Target presentation structure

~~~text
presentation/pages/explorer/
├── __init__.py
├── page.py
├── catalog.py
├── guided.py
├── saved.py
├── sql.py
├── inspector.py
└── dialogs.py
~~~

## 6. Authoritative tabs

1. Data Catalog
2. Guided Analytics
3. Saved Views
4. SQL

Surface Inspector opens from Data Catalog as a subview/drawer, not as a separate top-level route.

## 7. Explorer ownership boundary

Explorer owns:

- generic surface discovery/inspection
- bounded previews
- whitelisted semantic query composition
- deterministic generic visualization recommendation
- saved analytical views
- read-only SQL execution
- generic lineage/coverage views

Explorer does not own:

- new financial methodology
- mutation SQL
- arbitrary code execution
- automatic black-box insight generation
- replacement of curated domain workspaces

## 8. Dynamic typing policy

Explorer is the main legitimate dynamic-data exception.

Use:

~~~text
TabularScalar = str | int | float | bool | date | datetime | None
TabularRow = Mapping[str, TabularScalar]
~~~

or the equivalent Phase-04 contract.

Avoid Any for normal cell values.

Use object + narrowing when a driver returns an unknown type not yet normalized.

### Dynamic null semantics

A null cell remains null and renders as unavailable/blank according to column semantics. Explorer must not coerce unknown numeric cells to 0, unknown booleans to False, or unknown text to an invented category. Generic visualization builders must exclude or gap null observations according to chart type rather than silently manufacturing values.

## 9. Catalog workstream

### KPI EXPL-CAT-01: Expected Surfaces

### KPI EXPL-CAT-02: Discovered Surfaces

### KPI EXPL-CAT-03: Compatibility Status

### KPI EXPL-CAT-04: Analytical Surfaces

### KPI EXPL-CAT-05: Drill / Evidence / Operations Surface Counts

These are catalog context metrics, not business KPIs.

## 10. Visual EXPL-V01: Surface Count by Layer

Bar by storage layer.

Preserve current catalog layer usage question.

## 11. Visual EXPL-V02: Surface Usage Mix

Bar/100% composition by:

- Analytical
- Drill
- Operations
- Evidence
- Not Used

Do not use pie when ranking/comparison is more useful.

## 12. Visual EXPL-V03: Top Tables by Row Count

Horizontal ranked bars.

Use discovered row counts.

No full COUNT(*) query solely for visualization if catalog snapshot already provides row counts.

## 13. Visual EXPL-V04: Catalog Lineage Sunburst

Preserve current hierarchy:

- layer
- domain
- surface

Value:

- surface count or row-count weighting only when clearly labeled.

## 14. Visual EXPL-V05: Catalog Lineage Sankey

Flow:

- producer/domain/layer relationships available from atlas metadata.

Do not imply row-level lineage where only surface-level lineage exists.

## 15. Catalog filter contract

Typed filters:

- layer
- domain
- usage category
- availability
- search

Search covers stable catalog metadata only.

## 16. Surface Inspector

Required sections:

- identity
- layer/domain
- grain
- producer
- purpose
- compatibility status
- row count
- columns/types
- usage classification
- preview
- column filters
- sort
- export
- related lineage

## 17. Preview query safety

Surface previews:

- validate schema/table identifiers
- whitelist column names
- parameterize values
- cap rows
- whitelist sort columns
- never concatenate arbitrary WHERE fragments from UI

## 18. Dynamic table contract

TablePreviewResult returns:

- typed column metadata
- bounded tuple of TabularRow
- active filters
- sort
- row limit
- optional total/has-more metadata

Do not fake a static DTO per PFETL surface.

## 19. Guided Analytics workstream

Guided Analytics compiles only:

- registered DatasetSpec
- registered MetricSpec
- whitelisted dimensions
- semantic FilterSet
- safe sort
- bounded period/result size

## 20. Guided query contract

GuidedQuery must define:

- dataset ID
- dimensions
- metrics
- period
- filters
- sort
- limit

Compiler resolves:

- table
- expressions
- aggregation
- filter columns
- grouping
- ordering

No page-level SQL composition.

## 21. Guided recipe system

Current recipes such as:

- Net Worth & Cashflow
- Portfolio by Asset Class
- Expenses by Category
- Income Streams
- Tax by FY
- Asset Liquidity
- FX P&L
- Portfolio Tax-If-Sold

remain examples, not hard-coded special query implementations.

Recipes are serialized GuidedQuery presets.

## 22. Chart recommendation policy

The recommender is deterministic.

It may recommend:

- line
- bar
- stacked bar
- scatter
- table
- compact composition

based on:

- dimension count/type
- metric count/type
- temporal dimension
- category cardinality

It must not claim semantic meaning beyond registry metadata.

## 23. Visual EXPL-V06: Guided Result Visualization

Use the Phase-12/13 FigureSpec architecture.

The generic builder consumes:

- typed TabularRows
- MetricSpecs
- ChartSuggestion

It must preserve metric formatting.

No dynamic y-axis percent assumption.

## 24. Chart override

User may choose among only chart types valid for the result shape.

Disable invalid choices rather than rendering nonsense.

Examples:

- time dimension -> line/bar
- two numeric fields -> scatter
- many categories -> horizontal bar/table
- no dimension -> KPI/table

## 25. Saved Views workstream

Saved View stores stable serialized contracts, not rendered data.

Required metadata:

- view ID
- kind
- name
- query/request definition
- created/updated time
- schema/version compatibility metadata where already available

Replaying a saved view validates it against the current semantic/catalog contract.

## 26. Saved View compatibility

States:

- compatible
- degraded
- incompatible

Do not silently drop missing metrics/dimensions.

Display remediation/context.

## 27. SQL workstream

Read-only SQL remains an advanced mode.

Required protections:

- SELECT/CTE/read-only statement validation
- no DDL
- no DML
- no PRAGMA that mutates
- no ATTACH/INSTALL/LOAD or equivalent unsafe extension actions
- bounded result limit
- execution timeout where current runtime supports it
- read-only DuckDB connection

## 28. SQL result contract

SqlQueryResult includes:

- typed columns
- bounded TabularRows
- execution duration
- row count/limit state
- diagnostics

No arbitrary Python object cells escape normalization.

## 29. SQL export

CSV export may stream full bounded query result under explicit export limits.

Do not remove the interactive row cap merely because export was requested without a separate safety limit.

## 30. Lineage and recommendation drill

Catalog/Guided interactions may navigate to:

- curated domain workspace when a dataset has one
- Surface Inspector
- Saved View creation

Explorer does not cross-filter domain pages.

## 31. Information preservation

Map current capabilities:

- catalog coverage -> KPIs + EXPL-V01/V02
- top tables -> V03
- sunburst -> V04
- Sankey -> V05
- guided figure -> V06
- surface preview -> inspector
- saved views -> Saved tab
- SQL -> SQL tab
- export -> unified bounded export

No existing Explorer mode is removed.

## 32. Responsive layout

Wide:

- catalog filters + overview charts
- catalog table/inspector split view
- guided builder and result side-by-side where useful
- SQL editor/result stacked vertically

Narrow:

- all charts stack
- inspector becomes full-height drawer
- guided controls stack
- tables scroll horizontally
- SQL editor stays usable with horizontal code scroll
- no column/compatibility information removed

## 33. Performance

- catalog snapshot loaded once
- preview queries bounded
- guided results bounded/cached by stable request fingerprint
- saved-view replay uses same cache semantics
- SQL uses separate bounded result path
- no eager preview of all 82 surfaces

## 34. Testing

Cover:

- catalog filter
- missing/unexpected surface
- identifier validation
- preview column filter
- sort whitelist
- numeric/date/string filters
- guided compile
- semantic metric aggregation
- chart recommendation
- invalid chart override
- saved-view compatibility drift
- read-only SQL rejection cases
- bounded SQL result
- dynamic cell normalization

## 35. Architecture and typing

After Phase 46:

- no Any-based normal row model
- dynamic data uses bounded TabularScalar/Row
- page no SQL compiler logic
- recommender pure/testable
- SQL validator isolated
- saved-view persistence uses Phase-09 repository
- visualization uses FigureSpec

## 36. Acceptance criteria

- [ ] Explorer package decomposed into Catalog/Guided/Saved/SQL
- [ ] dynamic typing bounded without fake static DTOs
- [ ] catalog KPIs/visuals upgraded
- [ ] surface inspector upgraded
- [ ] guided compiler remains whitelist-based
- [ ] deterministic chart recommendation preserved
- [ ] FigureSpec used for guided visualization
- [ ] Saved Views validated on replay
- [ ] read-only SQL protections strengthened
- [ ] exports bounded
- [ ] current Explorer capability preserved
- [ ] query/performance budgets pass
- [ ] responsive behavior passes
- [ ] visual regression passes
- [ ] Core documentation convention applied
- [ ] full quality gate passes

## 37. Completion evidence

Provide:

- before/after Explorer tree
- dynamic-type contract
- catalog capability map
- guided-query compiler tests
- SQL rejection matrix
- saved-view compatibility fixtures
- old/new capability map
- query-count report
- wide/narrow screenshots
- typing-debt delta

## 38. Non-goals

Do not turn Explorer into an unrestricted SQL IDE or an automated BI generator.

Explorer remains a safe, transparent analytical workbench over PFETL surfaces.
