"""Stateful application session controller synchronizing ``AppContext`` and ``QueryCache``."""

from __future__ import annotations

from pfetl_analytics_studio.application.context import AppContext, RunOption, RunSelectionMode
from pfetl_analytics_studio.application.profile import PFETLProfile
from pfetl_analytics_studio.data import (
    CatalogSnapshot,
    ControlPlaneReader,
    ControlPlaneState,
    DuckDBReader,
    PFETLCatalog,
    PFETLDataAccessError,
    QueryCache,
    RunProvenance,
    WarehouseState,
    evaluate_profile_drift,
)
from pfetl_analytics_studio.semantic import (
    FilterCatalogResolver,
    FilterSet,
    PeriodRequest,
    PeriodResolver,
)


class AppSessionManager:
    """Stateful session controller synchronizing ``AppContext`` transitions and ``QueryCache``."""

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
        self._context = AppContext(profile=initial_profile)

    @property
    def context(self) -> AppContext:
        """Return current immutable ``AppContext`` snapshot."""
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
        """Pin provenance to a historical ``run_id`` or revert to latest successful run."""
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
        """Update requested ``PeriodPreset`` and resolve boundaries when DuckDB is available."""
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
        """Update normalized global ``FilterSet`` and advance refresh token."""
        self._context = self._context.model_copy(
            update={
                "filters": filters,
                "refresh_token": self._context.refresh_token + 1,
            }
        )
        return self._context

    def set_active_tab(self, route_id: str, tab_id: str) -> AppContext:
        """Persist active sub-tab for ``route_id`` across period/filter reloads."""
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

    def check_run_freshness(self) -> bool:
        """Detect newly completed PFETL runs in Control Plane and invalidate stale cache."""
        profile = self._context.profile
        if profile is None or not self._hydrated:
            return False
        cp_reader = ControlPlaneReader(profile)
        if cp_reader.get_state() != ControlPlaneState.AVAILABLE or not cp_reader.table_exists(
            "cp_runs"
        ):
            return False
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
        except PFETLDataAccessError:
            return False
        latest_id = str(row["run_id"]) if row and row.get("run_id") else None
        if not latest_id or latest_id == self._context.analytical_run_id:
            return False
        old_id = self._context.analytical_run_id
        if self._context.profile_id and old_id:
            self.cache.invalidate_run(self._context.profile_id, old_id)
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
            self._hydrated = True
            return

        catalog = PFETLCatalog(profile)
        entries, report = catalog.discover()
        cat_snap = CatalogSnapshot.from_entries(entries)
        runs = self._load_run_options(profile)
        latest_prov = catalog.get_latest_provenance()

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
        """Resolve ``PeriodRequest`` against ``silver.dim_calendar`` when DuckDB is unlocked."""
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


__all__ = ["AppSessionManager"]
