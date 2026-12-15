"""Control Plane queries for provider HTTP requests and run failures."""

from __future__ import annotations

from typing import Any

from pfetl_analytics_studio.analytics.operations.models import (
    ProviderRequestFilter,
    ProviderRequestRecord,
    RunFailureRecord,
)
from pfetl_analytics_studio.analytics.operations.runs.queries import (
    cp_table_exists,
    parse_date,
    parse_ts,
)
from pfetl_analytics_studio.analytics.shared import OverviewKPI
from pfetl_analytics_studio.data import ControlPlaneReader
from pfetl_analytics_studio.semantic import MetricFormat


def query_provider_requests(
    cp_reader: ControlPlaneReader,
    filters: ProviderRequestFilter,
) -> tuple[tuple[ProviderRequestRecord, ...], tuple[str, ...], tuple[str, ...]]:
    """Query `cp_external_provider_requests`."""
    if not cp_table_exists(cp_reader, "cp_external_provider_requests"):
        return (), (), ()

    where: list[str] = []
    params: list[Any] = []
    if filters.run_id:
        where.append("run_id = ?")
        params.append(filters.run_id)
    if filters.provider:
        where.append("provider = ?")
        params.append(filters.provider)
    if filters.status:
        where.append("status = ?")
        params.append(filters.status)

    where_sql = f"WHERE {' AND '.join(where)}" if where else ""
    limit_val = max(1, min(int(filters.limit), 500))
    rows = cp_reader.fetch_all(
        f"""
        SELECT
            request_id, run_id, provider, entity, requested_start, requested_end,
            attempt_count, status, failure_class, final_error, created_at
        FROM cp_external_provider_requests
        {where_sql}
        ORDER BY created_at DESC, rowid DESC
        LIMIT ?;
        """,
        [*params, limit_val],
    )
    reqs = tuple(
        ProviderRequestRecord(
            request_id=str(r.get("request_id") or ""),
            run_id=str(r.get("run_id") or ""),
            provider=str(r.get("provider") or ""),
            entity=str(r.get("entity") or ""),
            requested_start=parse_date(r.get("requested_start")),
            requested_end=parse_date(r.get("requested_end")),
            attempt_count=int(r.get("attempt_count") or 0),
            status=str(r.get("status") or ""),
            failure_class=str(r["failure_class"]) if r.get("failure_class") is not None else None,
            final_error=str(r["final_error"]) if r.get("final_error") is not None else None,
            created_at=parse_ts(r.get("created_at")),
            created_at_raw=str(r.get("created_at") or ""),
        )
        for r in rows
    )
    provs = tuple(
        str(x["provider"])
        for x in cp_reader.fetch_all(
            "SELECT DISTINCT provider FROM cp_external_provider_requests WHERE provider IS NOT NULL ORDER BY provider;"
        )
    )
    statuses = tuple(
        str(x["status"])
        for x in cp_reader.fetch_all(
            "SELECT DISTINCT status FROM cp_external_provider_requests WHERE status IS NOT NULL ORDER BY status;"
        )
    )
    return reqs, provs, statuses


def query_run_failures(
    cp_reader: ControlPlaneReader,
    *,
    run_id: str | None = None,
    limit: int = 200,
) -> tuple[RunFailureRecord, ...]:
    """Query `cp_run_failures`."""
    if not cp_table_exists(cp_reader, "cp_run_failures"):
        return ()
    where_sql = "WHERE run_id = ?" if run_id else ""
    params: list[Any] = [run_id] if run_id else []
    params.append(max(1, min(int(limit), 500)))
    rows = cp_reader.fetch_all(
        f"""
        SELECT
            id, run_id, failed_isin, stage, error_type, error_message,
            traceback_log, failure_domain, created_at
        FROM cp_run_failures
        {where_sql}
        ORDER BY created_at DESC, id DESC
        LIMIT ?;
        """,
        params,
    )
    return tuple(
        RunFailureRecord(
            id=int(r.get("id") or 0),
            run_id=str(r.get("run_id") or ""),
            failed_isin=str(r["failed_isin"]) if r.get("failed_isin") is not None else None,
            stage=str(r.get("stage") or ""),
            error_type=str(r.get("error_type") or ""),
            error_message=str(r.get("error_message") or ""),
            traceback_log=str(r["traceback_log"]) if r.get("traceback_log") is not None else None,
            failure_domain=str(r.get("failure_domain") or ""),
            created_at=parse_ts(r.get("created_at")),
            created_at_raw=str(r.get("created_at") or ""),
        )
        for r in rows
    )


def build_providers_kpis(
    reqs: tuple[ProviderRequestRecord, ...],
    failures: tuple[RunFailureRecord, ...],
) -> tuple[OverviewKPI, ...]:
    """Build 4 KPIs for Providers & Failures tab."""
    total_reqs = len(reqs)
    cached_cnt = sum(1 for r in reqs if r.status.upper() == "CACHED")
    cache_rate = (cached_cnt / total_reqs) if total_reqs else None
    total_attempts = sum(r.attempt_count for r in reqs)
    return (
        OverviewKPI(
            kpi_id="ops_prov_reqs",
            label="External Provider Requests",
            value=float(total_reqs),
            format=MetricFormat.INTEGER,
            subtitle="Filtered records from cp_external_provider_requests",
            source_table="cp_external_provider_requests",
            drill_route="/operations",
            available=True,
        ),
        OverviewKPI(
            kpi_id="ops_prov_cache_hit",
            label="Cache Hit Rate %",
            value=cache_rate,
            format=MetricFormat.PERCENT,
            subtitle=f"{cached_cnt} cached of {total_reqs} requests",
            source_table="cp_external_provider_requests",
            drill_route="/operations",
            available=cache_rate is not None,
        ),
        OverviewKPI(
            kpi_id="ops_prov_attempts",
            label="Network Fetch Attempts",
            value=float(total_attempts),
            format=MetricFormat.INTEGER,
            subtitle="Cumulative attempt_count across filtered requests",
            source_table="cp_external_provider_requests",
            drill_route="/operations",
            available=True,
        ),
        OverviewKPI(
            kpi_id="ops_run_failures",
            label="Recorded Run Failures",
            value=float(len(failures)),
            format=MetricFormat.INTEGER,
            subtitle="Diagnostic rows in cp_run_failures",
            source_table="cp_run_failures",
            drill_route="/operations",
            available=True,
        ),
    )
