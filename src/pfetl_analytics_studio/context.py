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

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from pfetl_analytics_studio.data import (
    CacheKey,
    CacheStats,
    CatalogSnapshot,
    CompatibilityReport,
    CompatibilityStatus,
    ControlPlaneReader,
    ControlPlaneState,
    DriftCheckResult,
    DuckDBReader,
    PFETLCatalog,
    PFETLDataAccessError,
    QueryCache,
    RunHeader,
    RunHeads,
    RunProvenance,
    WarehouseState,
    evaluate_profile_drift,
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


class WarehouseAccess(StrEnum):
    """Warehouse analytical access level derived from publication and lock state."""

    READY = "ready"
    LIMITED = "limited"
    BLOCKED = "blocked"


class WarehouseScopeReason(StrEnum):
    """Ordered access-precedence reasons for `WarehouseScope`."""

    NO_PROFILE = "no_profile"
    WAREHOUSE_LOCKED = "warehouse_locked"
    WAREHOUSE_UNAVAILABLE = "warehouse_unavailable"
    INCOMPATIBLE_CONTRACT = "incompatible_contract"
    MISSING_COMMITTED_PROVENANCE = "missing_committed_provenance"
    AMBIGUOUS_COMMIT = "ambiguous_commit"
    FAILED_BEFORE_COMMIT = "failed_before_commit"
    CURRENT = "current"


_COMMITTED_STATES: frozenset[str] = frozenset({"FULLY_COMMITTED", "CONVERGED", "COMMITTED"})
_PRECOMMIT_FAILED_STATES: frozenset[str] = frozenset({"NOT_STARTED", "STARTED", "ROLLED_BACK"})


@dataclass(frozen=True)
class WarehouseFileIdentity:
    """Stat-based identity snapshot for the DuckDB warehouse file."""

    exists: bool
    size: int | None
    mtime_ns: int | None
    stat_ok: bool


def sample_duckdb_identity(profile: PFETLProfile) -> WarehouseFileIdentity:
    """Sample DuckDB path existence, byte size, and nanosecond mtime safely."""
    try:
        st = profile.duckdb_path.stat()
        return WarehouseFileIdentity(
            exists=True,
            size=int(st.st_size),
            mtime_ns=int(st.st_mtime_ns),
            stat_ok=True,
        )
    except OSError:
        return WarehouseFileIdentity(
            exists=False,
            size=None,
            mtime_ns=None,
            stat_ok=False,
        )


def _is_newer_attempt(attempt: RunHeader, committed: RunHeader) -> bool:
    """Return True if `attempt` is newer than `committed` by `(started_at, run_id)`."""
    if attempt.run_id == committed.run_id:
        return False
    if attempt.started_at is not None and committed.started_at is not None:
        return (attempt.started_at, attempt.run_id) > (committed.started_at, committed.run_id)
    if attempt.started_at is not None and committed.started_at is None:
        return True
    if attempt.started_at is None and committed.started_at is not None:
        return False
    return attempt.run_id > committed.run_id


class WarehouseScope(BaseModel):
    """Immutable analytical warehouse identity, generation, and access decision."""

    model_config = ConfigDict(frozen=True)

    profile_id: str
    analytical_run_id: str | None = None
    generation: int = 0
    settings_snapshot_id: str | None = None
    rules_snapshot_id: str | None = None
    access: WarehouseAccess = WarehouseAccess.BLOCKED
    reason: str = WarehouseScopeReason.NO_PROFILE


def evaluate_warehouse_scope(
    profile: PFETLProfile | None,
    *,
    generation: int,
    lock_exists: bool,
    duckdb_identity: WarehouseFileIdentity | None,
    compatibility: CompatibilityReport | None,
    run_heads: RunHeads | None,
    analytical_provenance: RunProvenance | None,
) -> WarehouseScope:
    """Evaluate `WarehouseScope` using the strict Phase 001 access precedence."""
    if profile is None:
        return WarehouseScope(
            profile_id="",
            generation=generation,
            access=WarehouseAccess.BLOCKED,
            reason=WarehouseScopeReason.NO_PROFILE,
        )

    pid = profile.profile_id
    if lock_exists or (
        compatibility is not None and compatibility.warehouse_state == WarehouseState.LOCKED
    ):
        return WarehouseScope(
            profile_id=pid,
            generation=generation,
            access=WarehouseAccess.BLOCKED,
            reason=WarehouseScopeReason.WAREHOUSE_LOCKED,
        )

    if (
        duckdb_identity is None
        or not duckdb_identity.stat_ok
        or not duckdb_identity.exists
        or compatibility is None
        or compatibility.warehouse_state != WarehouseState.AVAILABLE
    ):
        return WarehouseScope(
            profile_id=pid,
            generation=generation,
            access=WarehouseAccess.BLOCKED,
            reason=WarehouseScopeReason.WAREHOUSE_UNAVAILABLE,
        )

    if compatibility.status == CompatibilityStatus.INCOMPATIBLE:
        return WarehouseScope(
            profile_id=pid,
            generation=generation,
            access=WarehouseAccess.BLOCKED,
            reason=WarehouseScopeReason.INCOMPATIBLE_CONTRACT,
        )

    if (
        run_heads is None
        or run_heads.control_plane_state != ControlPlaneState.AVAILABLE
        or run_heads.committed is None
        or analytical_provenance is None
    ):
        return WarehouseScope(
            profile_id=pid,
            generation=generation,
            access=WarehouseAccess.BLOCKED,
            reason=WarehouseScopeReason.MISSING_COMMITTED_PROVENANCE,
        )

    committed = run_heads.committed
    attempt = run_heads.attempt
    settings_id = analytical_provenance.settings_snapshot_id
    rules_id = analytical_provenance.rules_snapshot_id

    if attempt is not None and _is_newer_attempt(attempt, committed):
        att_status = (attempt.status or "").strip().upper()
        att_commit = (attempt.commit_state or "").strip().upper()
        in_committed_set = att_status == "SUCCESS" and att_commit in _COMMITTED_STATES
        if not in_committed_set:
            if att_status == "FAILED" and att_commit in _PRECOMMIT_FAILED_STATES:
                return WarehouseScope(
                    profile_id=pid,
                    analytical_run_id=committed.run_id,
                    generation=generation,
                    settings_snapshot_id=settings_id,
                    rules_snapshot_id=rules_id,
                    access=WarehouseAccess.LIMITED,
                    reason=WarehouseScopeReason.FAILED_BEFORE_COMMIT,
                )
            return WarehouseScope(
                profile_id=pid,
                analytical_run_id=committed.run_id,
                generation=generation,
                settings_snapshot_id=settings_id,
                rules_snapshot_id=rules_id,
                access=WarehouseAccess.BLOCKED,
                reason=WarehouseScopeReason.AMBIGUOUS_COMMIT,
            )

    return WarehouseScope(
        profile_id=pid,
        analytical_run_id=committed.run_id,
        generation=generation,
        settings_snapshot_id=settings_id,
        rules_snapshot_id=rules_id,
        access=WarehouseAccess.READY,
        reason=WarehouseScopeReason.CURRENT,
    )


class ScopedQueryCache(QueryCache):
    """QueryCache wrapper that refuses to populate cache if warehouse scope is stale."""

    def __init__(self, cache: QueryCache, is_valid: Callable[[], bool]) -> None:
        super().__init__(max_entries=cache.max_entries)
        self._cache = cache
        self._is_valid = is_valid

    def get(self, key: CacheKey) -> object:
        """Return cached value only if the current warehouse scope is still valid."""
        if not self._is_valid():
            return None
        return self._cache.get(key)

    def set(self, key: CacheKey, value: object) -> None:
        """Populate underlying cache only if the warehouse scope is still valid."""
        if self._is_valid():
            self._cache.set(key, value)

    def get_or_compute(self, key: CacheKey, factory: Callable[[], object]) -> object:
        """Compute value and cache it only if the warehouse scope remained valid."""
        if self._is_valid():
            existing = self._cache.get(key)
            if existing is not None:
                return existing
        computed = factory()
        if self._is_valid():
            self._cache.set(key, computed)
        return computed

    def invalidate_run(self, profile_id: str, run_id: str) -> int:
        """Delegate run invalidation to underlying `QueryCache`."""
        return self._cache.invalidate_run(profile_id, run_id)

    def invalidate_profile(self, profile_id: str) -> int:
        """Delegate profile invalidation to underlying `QueryCache`."""
        return self._cache.invalidate_profile(profile_id)

    def clear(self) -> None:
        """Delegate clear to underlying `QueryCache`."""
        self._cache.clear()

    def stats(self) -> CacheStats:
        """Delegate stats to underlying `QueryCache`."""
        return self._cache.stats()


def is_warehouse_scope_still_valid(context: AppContext) -> bool:
    """Verify lock, DuckDB file identity, and run heads still match `context`."""
    profile = context.profile
    if profile is None:
        return False
    if profile.lock_path.exists():
        return False
    ident = sample_duckdb_identity(profile)
    if not ident.stat_ok or not ident.exists:
        return False
    heads = PFETLCatalog(profile).get_run_heads()
    if heads.control_plane_state != ControlPlaneState.AVAILABLE:
        return False
    committed_id = heads.committed.run_id if heads.committed is not None else None
    if committed_id != context.analytical_run_id:
        return False
    if heads.attempt != context.latest_attempt:
        return False
    return True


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
        description="82-surface data catalog, guided safe analytics, and read-only SQL",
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
    analytical_drift: DriftCheckResult | None = None
    latest_attempt: RunHeader | None = None
    warehouse_scope: WarehouseScope = Field(default_factory=lambda: WarehouseScope(profile_id=""))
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
        return None

    @property
    def is_warehouse_blocked(self) -> bool:
        """Return True when financial warehouse access is blocked."""
        return self.warehouse_scope.access == WarehouseAccess.BLOCKED

    @property
    def is_warehouse_limited(self) -> bool:
        """Return True when warehouse access is limited (e.g. failed precommit attempt)."""
        return self.warehouse_scope.access == WarehouseAccess.LIMITED

    @property
    def is_warehouse_locked(self) -> bool:
        """Return True if PFETL `pipeline.lock` currently guards DuckDB."""
        if self.compatibility is not None:
            if self.compatibility.warehouse_state == WarehouseState.LOCKED:
                return True
        return self.profile.lock_path.exists() if self.profile is not None else False

    @property
    def is_incompatible(self) -> bool:
        """Return True when upstream schema compatibility failed structurally."""
        return (
            self.compatibility is not None
            and self.compatibility.status == CompatibilityStatus.INCOMPATIBLE
        )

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
        self._generation = 0
        self._last_heads: RunHeads | None = None
        self._last_lock_exists: bool | None = None
        self._last_duckdb_identity: WarehouseFileIdentity | None = None
        initial_pid = initial_profile.profile_id if initial_profile is not None else ""
        self._context: AppContext = AppContext(
            profile=initial_profile,
            warehouse_scope=WarehouseScope(
                profile_id=initial_pid,
                generation=0,
                access=WarehouseAccess.BLOCKED,
                reason=WarehouseScopeReason.NO_PROFILE
                if initial_profile is None
                else WarehouseScopeReason.WAREHOUSE_UNAVAILABLE,
            ),
        )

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

        self._generation += 1
        self._last_heads = None
        self._last_lock_exists = None
        self._last_duckdb_identity = None
        new_pid = new_profile.profile_id if new_profile is not None else ""
        self._context = AppContext(
            profile=new_profile,
            run_mode=RunSelectionMode.LATEST_SUCCESSFUL,
            selected_run_id=None,
            analytical_run_id=None,
            analytical_provenance=None,
            analytical_drift=None,
            latest_attempt=None,
            warehouse_scope=WarehouseScope(
                profile_id=new_pid,
                generation=self._generation,
                access=WarehouseAccess.BLOCKED,
                reason=WarehouseScopeReason.NO_PROFILE
                if new_profile is None
                else WarehouseScopeReason.WAREHOUSE_UNAVAILABLE,
            ),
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
        if hydrate and new_profile is not None:
            self._hydrate_from_stores(force_reload_snapshots=True)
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
        self._generation += 1
        prof_id, run_id = self._context.cache_namespace
        if prof_id != "none":
            if run_id != "none":
                self.cache.invalidate_run(prof_id, run_id)
            else:
                self.cache.invalidate_profile(prof_id)

        self._context = self._context.model_copy(
            update={
                "period_options": None,
                "filter_options": None,
                "warehouse_scope": self._context.warehouse_scope.model_copy(
                    update={"generation": self._generation}
                ),
                "refresh_token": self._context.refresh_token + 1,
            }
        )
        self._hydrated = False
        if hydrate and self._context.profile is not None:
            self._hydrate_from_stores(force_reload_snapshots=True)
        return self._context

    def check_run_freshness(self) -> bool:
        """Detect run-head, lock, or DuckDB file changes and invalidate stale cache."""
        profile = self._context.profile
        if profile is None or not self._hydrated:
            return False

        lock_exists = profile.lock_path.exists()
        duck_ident = sample_duckdb_identity(profile)
        heads = PFETLCatalog(profile).get_run_heads()

        prev_heads = self._last_heads
        changed = (
            prev_heads is None
            or heads.committed != prev_heads.committed
            or heads.attempt != prev_heads.attempt
            or lock_exists != self._last_lock_exists
            or duck_ident != self._last_duckdb_identity
        )
        if not changed:
            return False

        self._generation += 1
        old_id = self._context.analytical_run_id
        if self._context.profile_id:
            if old_id:
                self.cache.invalidate_run(self._context.profile_id, old_id)
            else:
                self.cache.invalidate_profile(self._context.profile_id)

        self._context = self._context.model_copy(
            update={
                "period_options": None,
                "filter_options": None,
                "refresh_token": self._context.refresh_token + 1,
            }
        )
        self._hydrated = False
        self._hydrate_from_stores(force_reload_snapshots=False)
        return True

    def is_scope_current(self, expected_scope: WarehouseScope) -> bool:
        """Verify session generation, lock, DuckDB stat, and run heads still match `expected_scope`."""
        profile = self._context.profile
        if profile is None:
            return False
        if self._context.profile_id != expected_scope.profile_id:
            return False
        if self._generation != expected_scope.generation:
            return False
        lock_exists = profile.lock_path.exists()
        if lock_exists:
            return False
        duck_ident = sample_duckdb_identity(profile)
        if not duck_ident.stat_ok or not duck_ident.exists:
            return False
        if self._last_duckdb_identity is not None and duck_ident != self._last_duckdb_identity:
            return False
        heads = PFETLCatalog(profile).get_run_heads()
        if self._last_heads is not None and (
            heads.committed != self._last_heads.committed
            or heads.attempt != self._last_heads.attempt
        ):
            return False
        return True

    def scoped_cache(self, expected_scope: WarehouseScope) -> ScopedQueryCache:
        """Return a `ScopedQueryCache` that refuses writes if `expected_scope` goes stale."""
        return ScopedQueryCache(self.cache, lambda: self.is_scope_current(expected_scope))

    def _hydrate_from_stores(self, *, force_reload_snapshots: bool = False) -> None:
        """Inspect upstream read-only DuckDB & Control Plane safely without raising."""
        profile = self._context.profile
        if profile is None:
            self._hydrated = True
            return

        lock_exists = profile.lock_path.exists()
        duck_ident = sample_duckdb_identity(profile)
        catalog = PFETLCatalog(profile)
        entries, report = catalog.discover()
        cat_snap = CatalogSnapshot.from_entries(entries)
        runs = self._load_run_options(profile)
        heads = catalog.get_run_heads()

        committed_id = heads.committed.run_id if heads.committed is not None else None
        existing_analytical = self._context.analytical_provenance
        latest_prov: RunProvenance | None
        latest_drift: DriftCheckResult | None
        if (
            not force_reload_snapshots
            and committed_id is not None
            and existing_analytical is not None
            and existing_analytical.run_id == committed_id
        ):
            latest_prov = existing_analytical
            latest_drift = self._context.analytical_drift or evaluate_profile_drift(
                profile, latest_prov
            )
        elif committed_id is not None:
            latest_prov = catalog.get_run_provenance(committed_id)
            latest_drift = evaluate_profile_drift(profile, latest_prov)
        else:
            latest_prov = None
            latest_drift = None

        scope = evaluate_warehouse_scope(
            profile,
            generation=self._generation,
            lock_exists=lock_exists,
            duckdb_identity=duck_ident,
            compatibility=report,
            run_heads=heads,
            analytical_provenance=latest_prov,
        )

        self._last_heads = heads
        self._last_lock_exists = lock_exists
        self._last_duckdb_identity = duck_ident

        self._context = self._context.model_copy(
            update={
                "compatibility": report,
                "catalog_snapshot": cat_snap,
                "available_runs": runs,
                "analytical_run_id": committed_id,
                "analytical_provenance": latest_prov,
                "analytical_drift": latest_drift,
                "latest_attempt": heads.attempt,
                "warehouse_scope": scope,
            }
        )
        self._hydrate_provenance_and_drift(
            catalog=catalog,
            latest_prov=latest_prov,
            latest_drift=latest_drift,
            force_reload_snapshots=force_reload_snapshots,
        )
        if scope.access != WarehouseAccess.BLOCKED:
            self._hydrate_period()
        self._hydrated = True

    def _hydrate_provenance_and_drift(
        self,
        catalog: PFETLCatalog | None = None,
        latest_prov: RunProvenance | None = None,
        latest_drift: DriftCheckResult | None = None,
        force_reload_snapshots: bool = False,
    ) -> None:
        """Load selected or latest committed run provenance and evaluate TOML drift."""
        profile = self._context.profile
        if profile is None:
            return
        cat = catalog if catalog is not None else PFETLCatalog(profile)
        prov: RunProvenance | None
        if (
            self._context.run_mode == RunSelectionMode.HISTORICAL_RUN
            and self._context.selected_run_id
        ):
            existing_prov = self._context.provenance
            if (
                not force_reload_snapshots
                and existing_prov is not None
                and existing_prov.run_id == self._context.selected_run_id
            ):
                prov = existing_prov
                drift = self._context.drift or evaluate_profile_drift(profile, prov)
            else:
                prov = cat.get_run_provenance(self._context.selected_run_id)
                drift = evaluate_profile_drift(profile, prov)
        else:
            prov = latest_prov if latest_prov is not None else self._context.analytical_provenance
            if prov is None and not force_reload_snapshots:
                prov = cat.get_latest_provenance()
            drift = (
                latest_drift
                if latest_drift is not None and prov is not None
                else evaluate_profile_drift(profile, prov)
            )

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
