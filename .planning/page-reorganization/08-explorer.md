# 08 — Explorer Workspace

**Route:** `/explorer` (`route_id: explorer`)  
**Current Page Title:** `Explorer`  
**Current Page Description:** `82-surface data catalog, guided safe analytics, and read-only SQL`  
**Source Files:** `src/pfetl_analytics_studio/pages/explorer.py`, `src/pfetl_analytics_studio/pages/explorer_views.py`

---

## 1. Tabs (Current Order)

| Order | `tab_id` | Current Label | Icon | New Order | New Label |
|---:|---|---|---|---:|---|
| 1 | `catalog` | Data Catalog (82 Surfaces) | `dataset` | | |
| 2 | `guided` | Guided Analytics | `query_stats` | | |
| 3 | `saved` | Saved Views | `bookmarks` | | |
| 4 | `sql` | Advanced SQL (Read-Only) | `terminal` | | |

---

## 2. Tab 1: Data Catalog (`catalog`)

### KPI Strip (`pages/explorer.py`)

| Order | Current Title | Current Subtitle | New Order | New Title | New Subtitle |
|---:|---|---|---:|---|---|
| 1 | Expected Atlas Surfaces | `20 Bronze · 24 Silver · 22 Gold · 6 Meta · 10 CP` | | | |
| 2 | Discovered Surfaces | `Filtered view: {len(browse.entries)} surfaces` | | | |
| 3 | Gold & Silver Surfaces | Analytical marts & canonical drill facts | | | |
| 4 | Bronze & Control Plane | Raw evidence & operational audit tables | | | |

### Charts

| Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_catalog_lineage_sunburst_figure` | 82-Surface Atlas Sunburst (Layer × Surface) | Interactive hierarchy sized by row volume across Bronze, Silver, Gold, Meta & CP | | | |
| 2 | `build_catalog_lineage_sankey_figure` | Warehouse Lineage Flow (Bronze → Silver → Gold) | Surface progression from raw ingestion to conformed Silver, Gold marts & Audit | | | |
| 3 | `build_catalog_layer_usage_figure` | Surface Coverage by Layer | Distribution across Bronze, Silver, Gold, Meta, and Control Plane | | | |
| 4 | `build_catalog_top_tables_figure` | Largest Warehouse Surfaces by Row Count | Top 12 populated surfaces in the active profile | | | |

---

## 3. Tab 2: Guided Analytics (`guided`)
- Dataset & Metric Builder Controls
- `build_guided_explorer_figure` (Dynamic Guided Result Chart)
- Guided Result Table & CSV Export
- Save Guided View Dialog

## 4. Tab 3: Saved Views (`saved`)
- Saved Guided & SQL Views List / Replay / Delete

## 5. Tab 4: Advanced SQL (Read-Only) (`sql`)
- Read-Only SQL Editor, Starter Queries, Result Table, CSV Export, Save SQL View Dialog
