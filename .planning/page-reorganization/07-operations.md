# 07 — Operations Workspace (Exact UI Render Order)

**Route:** `/operations` (`route_id: operations`)  
**Current Page Title:** `Operations`  
**Current Page Description:** `PFETL runs, sync health, artifacts, providers, and forensic JSONL logs`  
**Source Files:** `src/pfetl_analytics_studio/pages/operations.py`, `src/pfetl_analytics_studio/analytics/operations_queries.py`

> Items below are listed in **exact top-to-bottom UI render order** per tab.

---

## Tabs (Exact Order)

| UI Order | `tab_id` | Current Label | Icon | New Order | New Label |
|---:|---|---|---|---:|---|
| 1 | `runs` | Runs & Sync Health | `history` | | |
| 2 | `sources` | Sources & Artifacts | `folder_copy` | | |
| 3 | `providers` | Providers & Failures | `cloud_sync` | | |
| 4 | `forensics` | Forensics & Evidence | `troubleshoot` | | |

---

## Tab 1: Runs & Sync Health (`runs`)

### Section 1.1: Warehouse Health Summary (`_render_warehouse_section`)
- 4 Layer Contract cards (`BRONZE`, `SILVER`, `GOLD`, `META`) + `Tracked Warehouse Tables` card.

### Section 1.2: Runs & Sync KPI Strip (`snap.kpis`)

| UI Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `ops_latest_status` | `Latest Run: {status}` | INTEGER | | | |
| 2 | `ops_latest_duration` | `Latest Duration ({dur})` | NUMBER | | | |
| 3 | `ops_run_success_rate` | Run Success Rate | PERCENT | | | |
| 4 | `ops_latest_sync` | `Latest Sync: {sync_status}` | INTEGER | | | |
| 5 | `ops_sync_totals` | Cumulative Synced Files | INTEGER | | | |
| 6 | `ops_contracts` | Data Contracts | INTEGER | | | |
| 7 | `ops_tracked_rows` | Warehouse Tracked Rows | INTEGER | | | |
| 8 | `ops_freshness` | Latest Schema Version | INTEGER | | | |

### Section 1.3: Charts (Exact Render Order in `_render_runs_body`)

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_ops_duration_trend_figure` | Run Duration Trend (Seconds) | Timestamp-derived runtime (`finished_at - started_at`) | | | |
| 2 | `build_ops_sync_outcomes_figure` | Sync Outcomes per Run | Actionable synced, healed, failed & deferred file counts | | | |
| 3 | `build_ops_status_breakdown_figure` | Run Status × Commit State | Independent lifecycle status vs commit state matrix | | | |
| 4 | `build_ops_version_timeline_figure` | Core Application Version Mix | Distribution of historical runs by PFETL Core version | | | |
| 5 | `build_ops_layer_contracts_figure` | Warehouse Data Contracts by Layer | Full-replace vs incremental contracts across Bronze/Silver/Gold | | | |
| 6 | `build_ops_table_row_counts_figure` | Top Warehouse Tables by Row Count | Diagnostic row counts across Silver & Gold schemas | | | |

### Section 1.4: Tables & Drawers
- Runs & Sync History Table (click → Run Detail Drawer)
- Warehouse Tracked Tables Row Count Table

---

## Tab 2: Sources & Artifacts (`sources`)

### Section 2.1: KPI Strip (`src.kpis`)

| UI Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `ops_src_files` | Registered Source Files | INTEGER | | | |
| 2 | `ops_src_size` | Vault Size (Filtered MB) | NUMBER | | | |
| 3 | `ops_src_synced` | Synced vs Removed | INTEGER | | | |
| 4 | `ops_src_events` | Artifact Run Events | INTEGER | | | |

### Section 2.2: Charts

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_ops_source_categories_figure` | Registered Files by Category | Top source categories in `cp_file_registry` | | | |
| 2 | `build_ops_source_freshness_timeline_figure` | Source File Sync Status Mix | SYNCED vs REMOVED / PENDING distribution | | | |
| 3 | `build_ops_artifact_events_figure` | Artifact Lifecycle Events & Convergence | Verbatim `event_type × convergence_result` across recent events | | | |

### Section 2.3: Tables & Drawers
- Source File Registry & Artifact Events Table (click → File Event Drawer + Payload Download)

---

## Tab 3: Providers & Failures (`providers`)

### Section 3.1: KPI Strip (`prov.kpis`)

| UI Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `ops_prov_reqs` | External Provider Requests | INTEGER | | | |
| 2 | `ops_prov_cache_hit` | Cache Hit Rate % | PERCENT | | | |
| 3 | `ops_prov_attempts` | Network Fetch Attempts | INTEGER | | | |
| 4 | `ops_run_failures` | Recorded Run Failures | INTEGER | | | |

### Section 3.2: Charts

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_ops_provider_status_figure` | Provider Requests by Status | CACHED vs SUCCESS vs FAILED across providers | | | |
| 2 | `build_ops_provider_attempts_figure` | Provider Attempt Count Distribution | 0 attempts (cache hits) vs retry attempt counts | | | |
| 3 | `build_ops_failure_domains_figure` | Run Failures by Domain & Stage | Recorded exceptions grouped by `failure_domain` and `stage` | | | |

### Section 3.3: Tables & Drawers
- Provider Requests Table & Run Failures Table (click → Failure Drawer)

---

## Tab 4: Forensics & Evidence (`forensics`)

### Section 4.1: KPI Strip (`summary.kpis`)

| UI Order | `kpi_id` | Current Label | Format | New Order | New Label | New Subtitle / Tooltip |
|---:|---|---|---|---|---|---|
| 1 | `for_total_events` | Total Forensic Events | INTEGER | | | |
| 2 | `for_malformed` | Malformed JSONL Lines | INTEGER | | | |
| 3 | `for_rows` | Emitted Row Count | INTEGER | | | |
| 4 | `for_cache` | Cache Hits / Misses | INTEGER | | | |
| 5 | `for_ops` | Root / Orphan Operations | INTEGER | | | |
| 6 | `for_workers` | Active Workers | INTEGER | | | |
| 7 | `for_stages` | Observed Pipeline Stages | INTEGER | | | |
| 8 | `for_errors` | Error / Critical Events | INTEGER | | | |

### Section 4.2: Charts

| UI Order | Builder | Current Title | Current Subtitle | New Order | New Title | New Subtitle / Info |
|---:|---|---|---|---:|---|---|
| 1 | `build_ops_forensic_severity_figure` | Severity & Outcome Breakdown | Normalized event counts by severity and outcome | | | |
| 2 | `build_ops_forensic_stage_figure` | Pipeline Stage Activity & Emitted Rows | Event count (bars) and emitted `context.rows` (line) | | | |
| 3 | `build_ops_forensic_slowest_ops_figure` | Slowest Operations (Duration in Seconds) | Only operations with emitted `duration_ms` converted to seconds (never synthesized) | | | |
| 4 | `build_ops_forensic_workers_figure` | Worker, Provider & Cache Activity | Emitted `worker_id`, `provider`, and `cache_hit` counters | | | |
| 5 | `build_ops_cache_hit_gauge_figure` | Forensic Cache Hit Rate Gauge | Observed cache efficiency against 80% target | | | |

### Section 4.3: Forensic Event Tree / Table & Drawer
- Forensic Event Drawer
