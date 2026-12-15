# Studio 2.0 — Gate A Audit Report (Platform Foundations: Phases 01–18)

Status: **PASSED**
Date: **2026-12-16**
Batch: **1–2 (Programme Constitution, Foundation Refactor, Presentation & Visualization Platform)**
Closing Phase: **Phase 18 — Analytical Loading & Query Orchestration**

---

## 1. Gate A Readiness Checklist (§ 27)

- [x] Phase 01–18 acceptance criteria complete
- [x] Architecture audit operational (`scripts/audit_arch.py`)
- [x] Typing-debt audit operational (`scripts/audit_typing_debt.py`)
- [x] Package architecture established (`contracts`, `data`, `semantic`, `persistence`, `application`, `analytics`, `presentation`, `visualization`, `runtime`, `reports`)
- [x] Persistence modularized (`persistence/` for SQLite stores, settings, saved views, reports)
- [x] Analytics domain pattern established (`analytics/<domain>/{models,queries,service}.py`)
- [x] Presentation architecture established (`presentation/{design_system,components,shell,pages}`)
- [x] Typed visualization contract established (`visualization/contracts/`)
- [x] Plotly adapter established (`visualization/plotly/`)
- [x] Visualization primitives established (`visualization/primitives/`)
- [x] Analytical components established (`presentation/components/`)
- [x] Design system established (`presentation/design_system/`)
- [x] Interaction framework established (`presentation/components/{events,interaction}.py`)
- [x] Loading & query orchestration established (`application/orchestration.py`, `data/duckdb/instrumentation.py`, `presentation/components/async_loader.py`)

---

## 2. Package Tree (`src/pfetl_analytics_studio`)

```text
src/pfetl_analytics_studio/
├── analytics/        # Domain analytical services & projections (overview, household, investments, wealth, tax, fire, explorer, operations, shared)
├── application/      # AppContext, AppSessionManager, bootstrap, commands, navigation, orchestration, profile, routing
├── contracts/        # Zero-Any shared contracts (ids, errors, query, tabular)
├── data/             # DuckDB reader/session/instrumentation, Control Plane reader, QueryCache, catalog/compatibility/drift, exports, logs
├── pages/            # Legacy route-level page modules (scheduled for domain redesign in Phases 19–45)
├── persistence/      # Local-first SQLite/JSON persistence (recent profiles, saved views, custom reports, settings)
├── presentation/     # Design system, responsive tokens, standardized components, shell, and redesigned pages
├── reports/          # Deterministic prebuilt/custom report engine and PDF/XLSX/CSV exporters
├── runtime/          # CLI, NiceGUI server lifecycle, healthz, tray host
├── semantic/         # Datasets, metrics, periods, filters, and registries
├── ui/               # Legacy UI helpers & compatibility shims (scheduled for retirement as domains migrate)
└── visualization/    # Typed chart contracts, Plotly adapter, and visualization primitive library
```

---

## 3. Architecture Audit & Compatibility Shims

- **Architecture Audit (`scripts/audit_arch.py`)**: `PASS` (`0` boundary violations across `contracts`, `data`, `semantic`, `persistence`, `application`, `analytics`, `presentation`, `visualization`, `runtime`, and `reports`).
- **Remaining Compatibility Shims & Owners**:
  - `src/pfetl_analytics_studio/ui/` (legacy chart builders, theme shims, downloads): owned by domain redesign phases (Phases 19–45) and final shim retirement (Phase 48).
  - `src/pfetl_analytics_studio/pages/` (legacy domain page modules): owned by domain redesign phases (Phases 19–45).
  - Root compatibility shims (`context.py`, `profile.py`, `data/*.py` legacy readers): owned by Phase 48 cleanup after all domain consumers migrate.

---

## 4. Typing-Debt Trend & Remaining Approved Suppressions

- **Typing-Debt Baseline (`typing-debt-baseline.json`)**: `1008` total findings (`995` `legacy_debt`, `12` `approved_external_boundary`, `1` `approved_framework_boundary`).
- **Gate A Policy Compliance**: `Typing Debt Audit` (`PASS`, `0` unapproved additions). Zero new `Any`, `cast()`, `# type: ignore`, `# pyright: ignore`, `# pylint: disable`, or `# noqa` introduced across Phases 04–18 typed packages (`contracts`, `visualization`, `presentation`, `application/orchestration.py`, `data/duckdb/instrumentation.py`).
- **Remaining Approved Suppressions (`typing-suppression-allowlist.json`)**:
  - `reports/exporters.py` (`mypy: import-untyped`, Category A — ReportLab/XlsxWriter, owner Phase 47)
  - `tray.py` (`mypy: import-untyped`, Category A — pystray, owner Phase 08/runtime cleanup)
  - `ui/downloads.py` (`ruff: ARG001`, Category B — legacy NiceGUI callback signature, owner Phase 11/ui retirement)
  - `server.py` (`pyright: reportUnknownMemberType`, Category B — `ui.run()` kwargs typing)

---

## 5. Performance & Query-Budget Baseline

Representative workspace query budgets and deterministic instrumentation contracts established via `QueryBudgetSpec`, `InstrumentedQueryPort`, `QueryCoordinator`, `PerformanceRecorder`, and `LazyTabController`:

| Workspace / Capability | Budget Target (`max_query_groups`) | Repeated Table Scan Limit | Shared Snapshot / Bounded Policy |
| :--- | :---: | :---: | :--- |
| **Overview** (`OverviewService.get_snapshot`) | Shared monthly/KPI snapshot | `<= 2` scans/table | Single coordinated snapshot across cards & charts; cache keyed by `(profile_id, run_id, period, filters)` |
| **Household** (`Income / Expense / Budget / Cashflow`) | Tab-scoped snapshot | `<= 2` scans/table | Inactive tabs deferred via `LazyTabController`; transaction drill paginated (`limit`/`offset`) |
| **Investments** (`Portfolio / Performance / Lots`) | `<= 4` query groups per tab | `<= 1–2` scans/table | Single performance history + holdings snapshot shared across XIRR, alpha, drawdown & FX visuals; bounded lot pages |
| **Operations** (`Runs / Sources / Providers / Forensics`) | Tab-scoped control-plane + health read | `<= 2` scans/table | Lazy tab activation; large payloads streamed/bounded (`> 1 MiB` threshold) |

Deterministic orchestration guarantees verified in `tests/application/test_query_orchestration.py` and `tests/presentation/test_loading_orchestration.py`:
- `QueryCache`: hit, miss, bounded LRU eviction, `invalidate_profile`, and `invalidate_run`.
- `QueryCoordinator` & `run_async_section`: `ContextIdentity` stale-response suppression (`LoadStatus.STALE_IGNORED` / `AsyncSectionStatus.STALE_IGNORED`) when profile, run, period, filter, or refresh token changes mid-flight.
- `LazyTabController`: inactive tabs execute `0` queries until activated; repeated activation reuses state for matching `ContextIdentity`.
- `run_progressive_sections`: secondary diagnostic failures render isolated error panels while keeping primary content intact.

---

## 6. Visual-Regression Baseline

- **Visual Regression Gate (`tests/presentation/test_design_system.py`, `tests/presentation/test_interaction.py`, `tests/visualization/test_primitives.py`)**: Active `Full`-tier quality gate engine (`PASS`).
- Covers design-system tokens, responsive layout rules, all confirmed visualization primitive families, empty/null/unavailable/locked/incompatible/failed states, and unselected vs selected/warning/active-filter interaction states.

---

## 7. Quality-Gate Summary

All **11** quality gate engines (`Ruff Check`, `Ruff Format`, `Mypy Typecheck`, `Doc Audit`, `Architecture Audit`, `Typing Debt Audit`, `Pyright Typecheck`, `Pylint Deep Analysis`, `Pytest Suite`, `Visual Regression`, and newly promoted `Performance Budget`) are active with **0 remaining `INACTIVE` scheduled gates**.
