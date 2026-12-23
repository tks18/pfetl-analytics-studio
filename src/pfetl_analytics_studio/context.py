"""Global application presentation context, navigation routes, and session state controller.

Owns
----
- `NavRoute`, `NAV_ROUTES`, `RunSelectionMode`, `RunOption`, and `AppContext` contracts.
- `AppSessionManager` coordinating profile/run/period/filter updates and `QueryCache` invalidation.

Does not own
------------
- NiceGUI widget rendering (`app.py`, `ui/`, `pages/`).
- Domain analytical SQL queries (`analytics/`).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from pfetl_analytics_studio.data import (
    CatalogSnapshot,
    CompatibilityReport,
    CompatibilityStatus,
    ControlPlaneReader,
    ControlPlaneState,
    DriftCheckResult,
    DuckDBReader,
    PFETLCatalog,
    PFETLDataAccessError,
    PublicationConsistencyReport,
    QueryCache,
    RunProvenance,
    WarehouseState,
    evaluate_profile_drift,
    probe_pipeline_lock,
    verify_publication_consistency,
)
from pfetl_analytics_studio.profile import PFETLProfile
from pfetl_analytics_studio.semantic import (
    FilterCatalogOptions,
    FilterCatalogResolver,
    FilterSet,
    PeriodCatalogOptions,
    PeriodContext,
    PeriodRequest,
    PeriodResolver,
)


class RunSelectionMode(StrEnum):
    """Mode determining which PFETL execution run supplies provenance and cache scope."""

    LATEST_SUCCESSFUL = "latest_successful"
    HISTORICAL_RUN = "historical_run"


@dataclass(frozen=True)
class NavRoute:
    """Fixed left-navigation route metadata descriptor."""

    route_id: str
    path: str
    label: str
    icon: str
    description: str
    requires_warehouse: bool = True


NAV_ROUTES: tuple[NavRoute, ...] = (
    NavRoute(
        route_id="overview",
        path="/overview",
        label="Overview",
        icon="dashboard",
        description="Monthly financial cockpit, attribution bridge, and data-health strip",
    ),
    NavRoute(
        route_id="household",
        path="/household",
        label="Household",
        icon="account_balance_wallet",
        description="Income resilience, core/non-core expenses, budget variance, and cashflow",
    ),
    NavRoute(
        route_id="wealth",
        path="/wealth",
        label="Wealth",
        icon="savings",
        description="Net worth balance sheet, liquidity runway, drawdown, and attribution",
    ),
    NavRoute(
        route_id="investments",
        path="/investments",
        label="Investments",
        icon="trending_up",
        description="Allocation, XIRR performance, benchmarks, FX, lots, and reconciliation",
    ),
    NavRoute(
        route_id="tax",
        path="/tax",
        label="Tax",
        icon="receipt_long",
        description="Financial-year tax position, reconciliation, and harvesting exposure",
    ),
    NavRoute(
        route_id="fire",
        path="/fire",
        label="FIRE",
        icon="local_fire_department",
        description="Financial independence targets, runway trajectories, and simulations",
    ),
    NavRoute(
        route_id="operations",
        path="/operations",
        label="Operations",
        icon="engineering",
        description="PFETL runs, sync health, artifacts, providers, and forensic JSONL logs",
        requires_warehouse=False,
    ),
    NavRoute(
        route_id="explorer",
        path="/explorer",
        label="Explorer",
        icon="explore",
        description="83-surface data catalog, guided safe analytics, and read-only SQL",
    ),
    NavRoute(
        route_id="reports",
        path="/reports",
        label="Reports",
        icon="description",
        description="Prebuilt and custom multi-format PDF, XLSX, CSV, and chart reports",
    ),
)

ROUTES_BY_ID: dict[str, NavRoute] = {r.route_id: r for r in NAV_ROUTES}


@dataclass(frozen=True)
class RunOption:
    """Selectable PFETL run summary shown in the shell run selector."""

    run_id: str
    label: str
    status: str | None
    commit_state: str | None
    started_at: str | None


class AppContext(BaseModel):
    """Immutable presentation context snapshot shared across shell and page renderers."""

    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    profile: PFETLProfile | None = None
    run_mode: RunSelectionMode = RunSelectionMode.LATEST_SUCCESSFUL
    selected_run_id: str | None = None
    analytical_run_id: str | None = None
    analytical_provenance: RunProvenance | None = None
    available_runs: tuple[RunOption, ...] = ()
    provenance: RunProvenance | None = None
    compatibility: CompatibilityReport | None = None
    catalog_snapshot: CatalogSnapshot | None = None
    drift: DriftCheckResult | None = None
    period_request: PeriodRequest = PeriodRequest()
    period_context: PeriodContext | None = None
    period_options: PeriodCatalogOptions | None = None
    filters: FilterSet = FilterSet()
    filter_options: FilterCatalogOptions | None = None
    active_tabs: dict[str, str] = Field(default_factory=dict)
    sidebar_collapsed: bool = False
    refresh_token: int = 0

    @property
    def profile_id(self) -> str | None:
        """Return active profile identifier, or `None` when no profile is loaded."""
        return self.profile.profile_id if self.profile is not None else None

    @property
    def historical_inspection_run_id(self) -> str | None:
        """Return run ID currently pinned for Operations/Forensics historical inspection."""
        if self.run_mode == RunSelectionMode.HISTORICAL_RUN and self.selected_run_id:
            return self.selected_run_id
        return self.effective_run_id

    @property
    def effective_run_id(self) -> str | None:
        """Return latest committed analytical PFETL run ID bound to current DuckDB state."""
        if self.analytical_run_id:
            return self.analytical_run_id
        if self.analytical_provenance is not None:
            return self.analytical_provenance.run_id
        return self.provenance.run_id if self.provenance is not None else None

    @property
    def is_warehouse_locked(self) -> bool:
        """Return True if an active OS lock currently guards DuckDB."""
        if self.compatibility is not None:
            if self.compatibility.warehouse_state == WarehouseState.LOCKED:
                return True
        return probe_pipeline_lock(self.profile.lock_path) if self.profile is not None else False

    @property
    def is_incompatible(self) -> bool:
        """Return True when upstream schema compatibility or publication checks failed."""
        return (
            self.compatibility is not None
            and self.compatibility.status == CompatibilityStatus.INCOMPATIBLE
        )

    @property
    def publication_report(self) -> PublicationConsistencyReport | None:
        """Return latest DuckDB-to-Control-Plane publication consistency report, if evaluated."""
        return self.compatibility.publication if self.compatibility is not None else None

    @property
    def is_publication_inconsistent(self) -> bool:
        """Return True when DuckDB publication state disagrees with Control Plane commit state."""
        report = self.publication_report
        return bool(report is not None and report.requires_recovery)

    @property
    def cache_namespace(self) -> tuple[str, str]:
        """Return `(profile_id, effective_run_id)` cache namespace tuple."""
        return (self.profile_id or "none", self.effective_run_id or "none")


class AppSessionManager:
    """Stateful session controller synchronizing `AppContext` transitions and `QueryCache`."""

    def __init__(
        self,
        initial_profile: PFETLProfile | None = None,
        cache: QueryCache | None = None,
    ) -> None:
        """Initialize session state lazily without performing upfront DB I/O.

        Parameters
        ----------
        initial_profile : PFETLProfile | None, optional
            Initial resolved profile supplied from CLI or profile picker.
        cache : QueryCache | None, optional
            Bounded query cache instance bound to this session.
        """
        self.cache = cache if cache is not None else QueryCache(max_entries=256)
        self._hydrated = False
        self._warehouse_fingerprint: tuple[str, int, int] | None = None
        self._context = AppContext(profile=initial_profile)

    @property
    def context(self) -> AppContext:
        """Return current immutable `AppContext` snapshot."""
        return self._context

    def ensure_hydrated(self) -> AppContext:
        """Hydrate catalog, provenance, drift, and period once when a profile is active."""
        if not self._hydrated:
            self._hydrate_from_stores()
        return self._context

    def switch_profile(
        self,
        new_profile: PFETLProfile | None,
        hydrate: bool = True,
    ) -> AppContext:
        """Switch active profile, reset run/period/filters, and evict prior profile cache."""
        old_id = self._context.profile_id
        if old_id is not None:
            self.cache.invalidate_profile(old_id)

        self._context = AppContext(
            profile=new_profile,
            run_mode=RunSelectionMode.LATEST_SUCCESSFUL,
            selected_run_id=None,
            analytical_run_id=None,
            analytical_provenance=None,
            available_runs=(),
            provenance=None,
            compatibility=None,
            catalog_snapshot=None,
            drift=None,
            period_request=PeriodRequest(),
            period_context=None,
            period_options=None,
            filters=FilterSet(),
            filter_options=None,
            sidebar_collapsed=self._context.sidebar_collapsed,
            refresh_token=self._context.refresh_token + 1,
        )
        self._hydrated = False
        self._warehouse_fingerprint = None
        if hydrate and new_profile is not None:
            self._hydrate_from_stores()
        return self._context

    def clear_profile(self) -> AppContext:
        """Deselect/unload the active profile and reset run/period/filter context."""
        return self.switch_profile(None, hydrate=False)

    def select_run(
        self,
        run_id: str | None,
        hydrate: bool = True,
    ) -> AppContext:
        """Pin provenance to a historical `run_id` or revert to latest successful run."""
        mode = (
            RunSelectionMode.HISTORICAL_RUN
            if run_id is not None
            else RunSelectionMode.LATEST_SUCCESSFUL
        )
        self._context = self._context.model_copy(
            update={
                "run_mode": mode,
                "selected_run_id": run_id,
                "refresh_token": self._context.refresh_token + 1,
            }
        )
        if hydrate and self._context.profile is not None:
            self._hydrate_provenance_and_drift()
        return self._context

    def set_period(
        self,
        request: PeriodRequest,
        hydrate: bool = True,
    ) -> AppContext:
        """Update requested `PeriodPreset` and resolve boundaries when DuckDB is available."""
        self._context = self._context.model_copy(
            update={
                "period_request": request,
                "period_context": None,
                "refresh_token": self._context.refresh_token + 1,
            }
        )
        if hydrate and self._context.profile is not None:
            self._hydrate_period()
        return self._context

    def set_filters(self, filters: FilterSet) -> AppContext:
        """Update normalized global `FilterSet` and advance refresh token."""
        self._context = self._context.model_copy(
            update={
                "filters": filters,
                "refresh_token": self._context.refresh_token + 1,
            }
        )
        return self._context

    def set_active_tab(self, route_id: str, tab_id: str) -> AppContext:
        """Persist active sub-tab for `route_id` across period/filter reloads."""
        updated_tabs = dict(self._context.active_tabs)
        updated_tabs[route_id] = tab_id
        self._context = self._context.model_copy(update={"active_tabs": updated_tabs})
        return self._context

    def set_sidebar_collapsed(self, collapsed: bool) -> AppContext:
        """Persist collapsed icon-rail state across route, period, and filter reloads."""
        self._context = self._context.model_copy(update={"sidebar_collapsed": collapsed})
        return self._context

    def refresh(self, hydrate: bool = True) -> AppContext:
        """Invalidate active run cache entries and reload compatibility/provenance state."""
        prof_id, run_id = self._context.cache_namespace
        if prof_id != "none" and run_id != "none":
            self.cache.invalidate_run(prof_id, run_id)

        self._context = self._context.model_copy(
            update={
                "period_options": None,
                "filter_options": None,
                "refresh_token": self._context.refresh_token + 1,
            }
        )
        self._hydrated = False
        if hydrate and self._context.profile is not None:
            self._hydrate_from_stores()
        return self._context

    def complete_delegated_refresh(
        self,
        *,
        preserve_historical_ops: bool = False,
    ) -> AppContext:
        """Invalidate the entire active profile cache and reload after a delegated Core run.

        Preserves active tabs, sidebar state, and supported period/filter requests while
        defaulting analytical selection to the latest verified publication.
        """
        prof_id = self._context.profile_id
        if prof_id is not None:
            self.cache.invalidate_profile(prof_id)

        next_mode = (
            self._context.run_mode
            if preserve_historical_ops
            else RunSelectionMode.LATEST_SUCCESSFUL
        )
        next_selected_run = self._context.selected_run_id if preserve_historical_ops else None
        self._context = self._context.model_copy(
            update={
                "run_mode": next_mode,
                "selected_run_id": next_selected_run,
                "period_context": None,
                "period_options": None,
                "filter_options": None,
                "refresh_token": self._context.refresh_token + 1,
            }
        )
        self._hydrated = False
        self._warehouse_fingerprint = None
        if self._context.profile is not None:
            self._hydrate_from_stores()
        return self._context

    @staticmethod
    def _compute_warehouse_fingerprint(profile: PFETLProfile) -> tuple[str, int, int] | None:
        """Capture resolved DuckDB file identity `(path, size, mtime_ns)` for swap detection."""
        try:
            stat = profile.duckdb_path.stat()
        except OSError:
            return None
        return (str(profile.duckdb_path.resolve()), stat.st_size, stat.st_mtime_ns)

    def check_run_freshness(self) -> bool:
        """Detect newly completed runs, restored snapshots, or lock release and refresh cache."""
        profile = self._context.profile
        if profile is None or not self._hydrated:
            return False

        current_fp = self._compute_warehouse_fingerprint(profile)
        previous_wh_state = (
            self._context.compatibility.warehouse_state
            if self._context.compatibility is not None
            else None
        )
        current_wh_state = DuckDBReader(profile).get_state()
        availability_changed = (
            previous_wh_state is not None
            and previous_wh_state != current_wh_state
            and current_wh_state == WarehouseState.AVAILABLE
        )
        fingerprint_changed = (
            self._warehouse_fingerprint is not None
            and current_fp is not None
            and current_fp != self._warehouse_fingerprint
        )

        latest_id: str | None = None
        cp_reader = ControlPlaneReader(profile)
        if cp_reader.get_state() == ControlPlaneState.AVAILABLE and cp_reader.table_exists(
            "cp_runs"
        ):
            try:
                row = cp_reader.fetch_one(
                    """
                    SELECT run_id
                    FROM cp_runs
                    WHERE UPPER(COALESCE(status, '')) = 'SUCCESS'
                    ORDER BY started_at DESC
                    LIMIT 1;
                    """
                )
                latest_id = str(row["run_id"]) if row and row.get("run_id") else None
            except PFETLDataAccessError:
                latest_id = None

        run_changed = bool(latest_id and latest_id != self._context.analytical_run_id)
        prev_pub = self._context.publication_report
        curr_pub = verify_publication_consistency(DuckDBReader(profile), cp_reader)
        publication_changed = prev_pub is not None and prev_pub.status != curr_pub.status
        if not (run_changed or fingerprint_changed or availability_changed or publication_changed):
            return False

        prof_id = self._context.profile_id
        old_id = self._context.analytical_run_id
        if prof_id:
            if fingerprint_changed or availability_changed or publication_changed or not old_id:
                self.cache.invalidate_profile(prof_id)
            else:
                self.cache.invalidate_run(prof_id, old_id)
        self._context = self._context.model_copy(
            update={
                "period_options": None,
                "filter_options": None,
                "refresh_token": self._context.refresh_token + 1,
            }
        )
        self._hydrated = False
        self._hydrate_from_stores()
        return True

    def _hydrate_from_stores(self) -> None:
        """Inspect upstream read-only DuckDB & Control Plane safely without raising."""
        profile = self._context.profile
        if profile is None:
            self._warehouse_fingerprint = None
            self._hydrated = True
            return

        catalog = PFETLCatalog(profile)
        entries, report = catalog.discover()
        cat_snap = CatalogSnapshot.from_entries(entries)
        runs = self._load_run_options(profile)
        latest_prov = catalog.get_latest_provenance()
        self._warehouse_fingerprint = self._compute_warehouse_fingerprint(profile)

        self._context = self._context.model_copy(
            update={
                "compatibility": report,
                "catalog_snapshot": cat_snap,
                "available_runs": runs,
                "analytical_run_id": latest_prov.run_id if latest_prov is not None else None,
                "analytical_provenance": latest_prov,
            }
        )
        self._hydrate_provenance_and_drift(catalog=catalog, latest_prov=latest_prov)
        self._hydrate_period()
        self._hydrated = True

    def _hydrate_provenance_and_drift(
        self,
        catalog: PFETLCatalog | None = None,
        latest_prov: RunProvenance | None = None,
    ) -> None:
        """Load selected or latest successful run provenance and evaluate TOML drift."""
        profile = self._context.profile
        if profile is None:
            return
        cat = catalog if catalog is not None else PFETLCatalog(profile)
        if (
            self._context.run_mode == RunSelectionMode.HISTORICAL_RUN
            and self._context.selected_run_id
        ):
            prov = cat.get_run_provenance(self._context.selected_run_id)
        else:
            prov = latest_prov if latest_prov is not None else cat.get_latest_provenance()

        drift = evaluate_profile_drift(profile, prov)
        self._context = self._context.model_copy(update={"provenance": prov, "drift": drift})

    def _hydrate_period(self) -> None:
        """Resolve `PeriodRequest` against `silver.dim_calendar` when DuckDB is unlocked."""
        profile = self._context.profile
        if profile is None:
            return
        duck_reader = DuckDBReader(profile)
        if duck_reader.get_state() != WarehouseState.AVAILABLE:
            return
        try:
            resolver = PeriodResolver(duck_reader)
            period_ctx = resolver.resolve(self._context.period_request)
            options = (
                self._context.period_options
                if self._context.period_options is not None
                else resolver.list_available_options()
            )
            f_options = (
                self._context.filter_options
                if self._context.filter_options is not None
                else FilterCatalogResolver(duck_reader).list_available_options()
            )
            self._context = self._context.model_copy(
                update={
                    "period_context": period_ctx,
                    "period_options": options,
                    "filter_options": f_options,
                }
            )
        except PFETLDataAccessError:
            pass

    @staticmethod
    def _load_run_options(profile: PFETLProfile) -> tuple[RunOption, ...]:
        """Fetch recent PFETL runs from Control Plane SQLite for the run selector dropdown."""
        cp_reader = ControlPlaneReader(profile)
        if cp_reader.get_state() != ControlPlaneState.AVAILABLE:
            return ()
        if not cp_reader.table_exists("cp_runs"):
            return ()
        try:
            rows = cp_reader.fetch_all(
                """
                SELECT run_id, started_at, status, commit_state, application_version
                FROM cp_runs
                ORDER BY started_at DESC
                LIMIT 20;
                """
            )
        except PFETLDataAccessError:
            return ()

        options: list[RunOption] = []
        for row in rows:
            run_id = str(row["run_id"])
            status = str(row["status"]) if row.get("status") else None
            commit_state = str(row["commit_state"]) if row.get("commit_state") else None
            started = str(row["started_at"])[:16] if row.get("started_at") else ""
            ver = f" {row['application_version']}" if row.get("application_version") else ""
            label = f"{run_id[:8]} ({status or 'UNKNOWN'}{ver}) — {started}".strip()
            options.append(
                RunOption(
                    run_id=run_id,
                    label=label,
                    status=status,
                    commit_state=commit_state,
                    started_at=str(row["started_at"]) if row.get("started_at") else None,
                )
            )
        return tuple(options)
