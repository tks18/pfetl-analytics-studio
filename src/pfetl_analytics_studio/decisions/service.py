"""Decision scope resolution and deterministic family evaluation service.

Owns
----
- `resolve_decision_currency`, `resolve_decision_scope`, and `DecisionService`.

Does not own
------------
- NiceGUI presentation, report exports, or write database connections.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import date

from pfetl_analytics_studio.context import (
    AppContext,
    WarehouseAccess,
    sample_duckdb_identity,
)
from pfetl_analytics_studio.data import (
    CacheKey,
    ControlPlaneState,
    DuckDBQueryPort,
    DuckDBReader,
    PFETLCatalog,
    PFETLDataAccessError,
    QueryCache,
    RunProvenance,
    build_cache_key,
)
from pfetl_analytics_studio.decisions.models import (
    ComparatorKind,
    Confidence,
    Decision,
    DecisionScope,
    DecisionStatus,
)
from pfetl_analytics_studio.profile import PFETLProfile
from pfetl_analytics_studio.semantic.periods import (
    ComparisonMode,
    PeriodContext,
    PeriodRequest,
    PeriodResolver,
    preset_display_name,
)

DecisionFamilyEvaluator = Callable[[DecisionScope, DuckDBQueryPort | None], Decision]


def resolve_decision_currency(provenance: RunProvenance | None) -> str | None:
    """Resolve canonical base currency strictly from committed run snapshot rules.

    Unlike legacy `OverviewService.resolve_currency_id`, a missing committed currency
    returns `None` rather than substituting a presentation default.
    """
    if provenance is None or not provenance.rules_payload:
        return None
    raw = provenance.rules_payload.get("DEFAULT_CURRENCY_ID")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    return None


def _map_comparator_kind(mode: ComparisonMode) -> ComparatorKind:
    """Map semantic `ComparisonMode` to `ComparatorKind`."""
    if mode == ComparisonMode.SAME_PERIOD_PREVIOUS_YEAR:
        return ComparatorKind.PRIOR_YEAR
    if mode == ComparisonMode.PRIOR_COMPLETED_FY:
        return ComparatorKind.PRIOR_FY
    if mode in (
        ComparisonMode.PREVIOUS_PERIOD,
        ComparisonMode.CUSTOM,
        ComparisonMode.FY_START_MONTH,
    ):
        return ComparatorKind.PRIOR_WINDOW
    return ComparatorKind.NONE


def resolve_decision_scope(
    context: AppContext,
    request: PeriodRequest,
    evaluation_date: date,
) -> DecisionScope | None:
    """Resolve an immutable `DecisionScope` from `AppContext`, or `None` if no profile."""
    if context.profile is None:
        return None

    currency_id = resolve_decision_currency(context.analytical_provenance)
    empty_current = PeriodContext(
        start_date=None,
        end_date=None,
        label=preset_display_name(request.preset),
        preset=request.preset,
        as_of_date=evaluation_date,
        is_empty=True,
    )

    if context.warehouse_scope.access == WarehouseAccess.BLOCKED:
        return DecisionScope(
            warehouse=context.warehouse_scope,
            current_period=empty_current,
            baseline_period=None,
            comparator_kind=ComparatorKind.NONE,
            filters=context.filters,
            currency_id=currency_id,
            evaluation_date=evaluation_date,
            reasons=(context.warehouse_scope.reason,),
        )

    try:
        with DuckDBReader(context.profile).session() as db:
            resolved = PeriodResolver(db).resolve_decision_windows(request, evaluation_date)
    except PFETLDataAccessError as exc:
        return DecisionScope(
            warehouse=context.warehouse_scope,
            current_period=empty_current,
            baseline_period=None,
            comparator_kind=ComparatorKind.NONE,
            filters=context.filters,
            currency_id=currency_id,
            evaluation_date=evaluation_date,
            reasons=(f"duckdb_access_error:{type(exc).__name__}",),
        )

    return DecisionScope(
        warehouse=context.warehouse_scope,
        current_period=resolved.current,
        baseline_period=resolved.baseline,
        comparator_kind=_map_comparator_kind(resolved.comparator_mode),
        filters=context.filters,
        currency_id=currency_id,
        evaluation_date=evaluation_date,
        missing_recent_month=resolved.missing_recent_month,
        reasons=resolved.reasons,
    )


def _is_profile_scope_fresh(profile: PFETLProfile, scope: DecisionScope) -> bool:
    """Verify lock absence, DuckDB file availability, and committed run head match `scope`."""
    if profile.profile_id != scope.warehouse.profile_id:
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
    if committed_id != scope.warehouse.analytical_run_id:
        return False
    return True


def _unavailable_decision(family_id: str, reason: str) -> Decision:
    """Build a typed unavailable `Decision` for blocked or stale runtime scopes."""
    return Decision(
        id=family_id,
        confidence=Confidence.UNAVAILABLE,
        status=DecisionStatus.UNAVAILABLE,
        args=(("reason", reason),),
        severity=0,
    )


class DecisionService:
    """Explicit family dispatcher with bounded generation-scoped caching and freshness guards."""

    def __init__(
        self,
        evaluators: Mapping[str, DecisionFamilyEvaluator] | None = None,
    ) -> None:
        self._evaluators: dict[str, DecisionFamilyEvaluator] = (
            dict(evaluators) if evaluators is not None else {}
        )

    def register_family(self, family_id: str, evaluator: DecisionFamilyEvaluator) -> None:
        """Register a named family evaluator."""
        self._evaluators[family_id] = evaluator

    def registered_families(self) -> tuple[str, ...]:
        """Return sorted registered family IDs."""
        return tuple(sorted(self._evaluators.keys()))

    @staticmethod
    def _build_family_cache_key(scope: DecisionScope, family_id: str) -> CacheKey:
        """Build a generation-, policy-, currency-, and comparator-scoped `CacheKey`."""
        run_key = f"{scope.warehouse.analytical_run_id or 'none'}:g{scope.warehouse.generation}"
        extra = {
            "policy_version": scope.policy_version,
            "generation": scope.warehouse.generation,
            "comparator_kind": scope.comparator_kind.value,
            "baseline_start": scope.baseline_period.start_date.isoformat()
            if scope.baseline_period and scope.baseline_period.start_date
            else None,
            "baseline_end": scope.baseline_period.end_date.isoformat()
            if scope.baseline_period and scope.baseline_period.end_date
            else None,
            "currency_id": scope.currency_id,
            "evaluation_date": scope.evaluation_date.isoformat(),
        }
        return build_cache_key(
            profile_id=scope.warehouse.profile_id or "none",
            run_id=run_key,
            query_name=f"decision:{family_id}",
            period=scope.current_period,
            filters=scope.filters,
            extra=extra,
        )

    def evaluate(
        self,
        scope: DecisionScope,
        families: tuple[str, ...],
        *,
        profile: PFETLProfile | None = None,
        cache: QueryCache | None = None,
    ) -> tuple[Decision, ...]:
        """Evaluate `families` in supplied order, caching valid results per scope."""
        if not families:
            return ()

        for fid in families:
            if fid not in self._evaluators:
                raise ValueError(f"Unknown decision family '{fid}'.")

        if scope.warehouse.access == WarehouseAccess.BLOCKED:
            return tuple(_unavailable_decision(fid, scope.warehouse.reason) for fid in families)

        if profile is not None and not _is_profile_scope_fresh(profile, scope):
            return tuple(_unavailable_decision(fid, "stale_warehouse_scope") for fid in families)

        results: list[Decision] = []
        for fid in families:
            evaluator = self._evaluators[fid]
            key = self._build_family_cache_key(scope, fid)
            if cache is not None:
                cached = cache.get(key)
                if isinstance(cached, Decision):
                    if profile is None or _is_profile_scope_fresh(profile, scope):
                        results.append(cached)
                        continue

            try:
                if profile is not None:
                    with DuckDBReader(profile).session() as db:
                        decision = evaluator(scope, db)
                else:
                    decision = evaluator(scope, None)
            except PFETLDataAccessError as exc:
                results.append(
                    _unavailable_decision(fid, f"data_access_error:{type(exc).__name__}")
                )
                continue

            if profile is not None and not _is_profile_scope_fresh(profile, scope):
                results.append(_unavailable_decision(fid, "stale_warehouse_scope"))
                continue

            if cache is not None and decision.status != DecisionStatus.UNAVAILABLE:
                cache.set(key, decision)
            results.append(decision)

        return tuple(results)
