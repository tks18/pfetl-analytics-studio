"""Authoritative DuckDB-to-Control-Plane publication consistency verification.

Compares the latest durable publication record in `meta.m_Publication_State` against
SQLite's latest committed `cp_runs` entry. Fails closed when publication evidence is
missing, ambiguous, unreadable, non-committed, or inconsistent so financial views and
reports never attribute uncommitted warehouse figures to an older successful run.
"""

from __future__ import annotations

import re
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.data.control_plane_reader import ControlPlaneReader
from pfetl_analytics_studio.data.duckdb_reader import DuckDBReader
from pfetl_analytics_studio.data.errors import (
    ControlPlaneState,
    PFETLDataAccessError,
    WarehouseState,
)

_COMMITTED_RUN_STATES: frozenset[str] = frozenset({"FULLY_COMMITTED", "CONVERGED", "COMMITTED"})
MIN_PUBLISHED_CORE_VERSION: tuple[int, int, int] = (13, 0, 3)
_SEMVER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)")


def _parse_core_version(raw: str | None) -> tuple[int, int, int] | None:
    """Parse a semantic version string such as 'v13.0.3' into a 3-integer tuple."""
    if not raw:
        return None
    match = _SEMVER_RE.match(raw.strip())
    if not match:
        return None
    return int(match.group(1)), int(match.group(2)), int(match.group(3))


class PublicationStatus(StrEnum):
    """Consistency classification between DuckDB publication state and Control Plane."""

    VERIFIED = "VERIFIED"
    LEGACY_UNTRACKED = "LEGACY_UNTRACKED"
    INCONSISTENT = "INCONSISTENT"
    UNAVAILABLE = "UNAVAILABLE"


class PublicationConsistencyReport(BaseModel):
    """Immutable outcome of comparing latest DuckDB publication with Control Plane."""

    model_config = ConfigDict(frozen=True)

    status: PublicationStatus
    duckdb_latest_run_id: str | None = None
    duckdb_latest_published_at: str | None = None
    duckdb_latest_status: str | None = None
    sqlite_latest_committed_run_id: str | None = None
    sqlite_run_status_for_duckdb_latest: str | None = None
    sqlite_commit_state_for_duckdb_latest: str | None = None
    published_core_version: str | None = None
    reason: str = ""
    remediation: str = ""

    @property
    def is_consistent(self) -> bool:
        """Return True when financial reads are permitted."""
        return self.status in {PublicationStatus.VERIFIED, PublicationStatus.LEGACY_UNTRACKED}

    @property
    def requires_recovery(self) -> bool:
        """Return True when an interrupted or mismatched publication blocks financial reads."""
        return self.status == PublicationStatus.INCONSISTENT


def _inconsistent(
    reason: str,
    *,
    duckdb_latest_run_id: str | None = None,
    duckdb_latest_published_at: str | None = None,
    duckdb_latest_status: str | None = None,
    sqlite_latest_committed_run_id: str | None = None,
    sqlite_run_status_for_duckdb_latest: str | None = None,
    sqlite_commit_state_for_duckdb_latest: str | None = None,
    remediation: str = (
        "Inspect Operations diagnostics, re-run PFETL Core cleanly, or restore a consistent "
        "DuckDB and Control Plane database pair before using financial views or reports."
    ),
) -> PublicationConsistencyReport:
    """Build a fail-closed INCONSISTENT publication consistency report."""
    return PublicationConsistencyReport(
        status=PublicationStatus.INCONSISTENT,
        duckdb_latest_run_id=duckdb_latest_run_id,
        duckdb_latest_published_at=duckdb_latest_published_at,
        duckdb_latest_status=duckdb_latest_status,
        sqlite_latest_committed_run_id=sqlite_latest_committed_run_id,
        sqlite_run_status_for_duckdb_latest=sqlite_run_status_for_duckdb_latest,
        sqlite_commit_state_for_duckdb_latest=sqlite_commit_state_for_duckdb_latest,
        reason=reason,
        remediation=remediation,
    )


def _read_latest_duckdb_publication(
    duckdb_reader: DuckDBReader,
) -> tuple[str, str | None, str] | PublicationConsistencyReport:
    """Read and validate the single latest authoritative row in `meta.m_Publication_State`."""
    try:
        pub_rows = duckdb_reader.fetch_all(
            """
            SELECT run_id, published_at, status
            FROM meta.m_Publication_State
            ORDER BY published_at DESC, run_id DESC
            LIMIT 2;
            """
        )
    except PFETLDataAccessError as exc:
        return _inconsistent(
            f"Unable to read latest publication record from meta.m_Publication_State: {exc}",
        )

    if not pub_rows:
        return _inconsistent(
            "Publication table meta.m_Publication_State exists but contains no publication records.",
        )

    latest_pub = pub_rows[0]
    duck_run_id = str(latest_pub["run_id"]).strip() if latest_pub.get("run_id") else ""
    duck_pub_at = (
        str(latest_pub["published_at"]) if latest_pub.get("published_at") is not None else None
    )
    duck_status = str(latest_pub["status"]).strip() if latest_pub.get("status") else ""

    if not duck_run_id:
        return _inconsistent(
            "Latest row in meta.m_Publication_State is missing a valid run_id.",
            duckdb_latest_published_at=duck_pub_at,
            duckdb_latest_status=duck_status or None,
        )

    if len(pub_rows) > 1:
        second_pub = pub_rows[1]
        second_pub_at = (
            str(second_pub["published_at"]) if second_pub.get("published_at") is not None else None
        )
        second_run_id = str(second_pub["run_id"]).strip() if second_pub.get("run_id") else ""
        if second_pub_at == duck_pub_at and second_run_id != duck_run_id:
            return _inconsistent(
                "Ambiguous latest DuckDB publication: multiple distinct runs share "
                f"published_at '{duck_pub_at}' ('{duck_run_id}' vs '{second_run_id}').",
                duckdb_latest_run_id=duck_run_id,
                duckdb_latest_published_at=duck_pub_at,
                duckdb_latest_status=duck_status or None,
            )

    if duck_status.upper() != "COMMITTED":
        return _inconsistent(
            f"Latest DuckDB publication run '{duck_run_id}' has non-committed status "
            f"'{duck_status or 'UNKNOWN'}'.",
            duckdb_latest_run_id=duck_run_id,
            duckdb_latest_published_at=duck_pub_at,
            duckdb_latest_status=duck_status or None,
        )

    return duck_run_id, duck_pub_at, duck_status


def _verify_against_control_plane(
    cp_reader: ControlPlaneReader,
    duck_run_id: str,
    duck_pub_at: str | None,
    duck_status: str,
) -> PublicationConsistencyReport:
    """Confirm the latest DuckDB publication matches SQLite's latest committed SUCCESS run."""
    try:
        if not cp_reader.table_exists("cp_runs"):
            return _inconsistent(
                "Control Plane table cp_runs is missing; cannot verify DuckDB publication "
                f"'{duck_run_id}'.",
                duckdb_latest_run_id=duck_run_id,
                duckdb_latest_published_at=duck_pub_at,
                duckdb_latest_status=duck_status,
            )

        sqlite_latest_row = cp_reader.fetch_one(
            """
            SELECT run_id
            FROM cp_runs
            WHERE UPPER(COALESCE(status, '')) = 'SUCCESS'
              AND UPPER(COALESCE(commit_state, '')) IN ('FULLY_COMMITTED', 'CONVERGED', 'COMMITTED')
            ORDER BY finished_at DESC, started_at DESC
            LIMIT 1;
            """
        )
        sqlite_duck_row = cp_reader.fetch_one(
            """
            SELECT run_id, status, commit_state, application_version
            FROM cp_runs
            WHERE run_id = ?
            LIMIT 1;
            """,
            (duck_run_id,),
        )
    except PFETLDataAccessError as exc:
        return _inconsistent(
            f"Unable to verify DuckDB publication '{duck_run_id}' against Control Plane: {exc}",
            duckdb_latest_run_id=duck_run_id,
            duckdb_latest_published_at=duck_pub_at,
            duckdb_latest_status=duck_status,
        )

    sqlite_latest_id = (
        str(sqlite_latest_row["run_id"]).strip()
        if sqlite_latest_row and sqlite_latest_row.get("run_id")
        else None
    )
    if sqlite_latest_id is None:
        return _inconsistent(
            f"DuckDB latest publication is run '{duck_run_id}', but Control Plane has no "
            "committed SUCCESS run.",
            duckdb_latest_run_id=duck_run_id,
            duckdb_latest_published_at=duck_pub_at,
            duckdb_latest_status=duck_status,
        )

    if sqlite_duck_row is None:
        return _inconsistent(
            f"Publication mismatch: DuckDB latest publication run '{duck_run_id}' does not "
            f"exist in Control Plane (latest committed Control Plane run: '{sqlite_latest_id}').",
            duckdb_latest_run_id=duck_run_id,
            duckdb_latest_published_at=duck_pub_at,
            duckdb_latest_status=duck_status,
            sqlite_latest_committed_run_id=sqlite_latest_id,
        )

    duck_cp_status = str(sqlite_duck_row["status"]).strip() if sqlite_duck_row.get("status") else ""
    duck_cp_commit = (
        str(sqlite_duck_row["commit_state"]).strip() if sqlite_duck_row.get("commit_state") else ""
    )

    if duck_cp_status.upper() != "SUCCESS" or duck_cp_commit.upper() not in _COMMITTED_RUN_STATES:
        return _inconsistent(
            f"Interrupted or uncommitted publication detected: DuckDB latest run '{duck_run_id}' "
            f"is marked '{duck_cp_status or 'UNKNOWN'}' / '{duck_cp_commit or 'UNKNOWN'}' in "
            f"Control Plane (last committed Control Plane run: '{sqlite_latest_id}').",
            duckdb_latest_run_id=duck_run_id,
            duckdb_latest_published_at=duck_pub_at,
            duckdb_latest_status=duck_status,
            sqlite_latest_committed_run_id=sqlite_latest_id,
            sqlite_run_status_for_duckdb_latest=duck_cp_status or None,
            sqlite_commit_state_for_duckdb_latest=duck_cp_commit or None,
        )

    if duck_run_id != sqlite_latest_id:
        return _inconsistent(
            f"Publication mismatch: DuckDB latest committed run '{duck_run_id}' does not match "
            f"Control Plane latest committed run '{sqlite_latest_id}'.",
            duckdb_latest_run_id=duck_run_id,
            duckdb_latest_published_at=duck_pub_at,
            duckdb_latest_status=duck_status,
            sqlite_latest_committed_run_id=sqlite_latest_id,
            sqlite_run_status_for_duckdb_latest=duck_cp_status,
            sqlite_commit_state_for_duckdb_latest=duck_cp_commit,
        )

    app_ver_raw = (
        str(sqlite_duck_row["application_version"]).strip()
        if sqlite_duck_row.get("application_version")
        else None
    )
    parsed_ver = _parse_core_version(app_ver_raw)
    if parsed_ver is None or parsed_ver < MIN_PUBLISHED_CORE_VERSION:
        min_str = ".".join(str(p) for p in MIN_PUBLISHED_CORE_VERSION)
        return _inconsistent(
            f"Unsupported published Core warehouse version '{app_ver_raw or 'UNKNOWN'}' "
            f"for run '{duck_run_id}'. Refresh the warehouse with PFETL Core >= {min_str} "
            "before using financial views or reports.",
            duckdb_latest_run_id=duck_run_id,
            duckdb_latest_published_at=duck_pub_at,
            duckdb_latest_status=duck_status,
            sqlite_latest_committed_run_id=sqlite_latest_id,
            sqlite_run_status_for_duckdb_latest=duck_cp_status,
            sqlite_commit_state_for_duckdb_latest=duck_cp_commit,
            remediation=(
                f"Run PFETL Core >= {min_str} to republish the warehouse with updated tax, "
                "drawdown, liquidation, and FIRE semantics."
            ),
        )

    return PublicationConsistencyReport(
        status=PublicationStatus.VERIFIED,
        duckdb_latest_run_id=duck_run_id,
        duckdb_latest_published_at=duck_pub_at,
        duckdb_latest_status=duck_status,
        sqlite_latest_committed_run_id=sqlite_latest_id,
        sqlite_run_status_for_duckdb_latest=duck_cp_status,
        sqlite_commit_state_for_duckdb_latest=duck_cp_commit,
        published_core_version=app_ver_raw,
    )


def verify_publication_consistency(
    duckdb_reader: DuckDBReader,
    cp_reader: ControlPlaneReader,
) -> PublicationConsistencyReport:
    """Verify the latest DuckDB publication matches SQLite's latest committed SUCCESS run.

    Parameters
    ----------
    duckdb_reader : DuckDBReader
        Read-only DuckDB warehouse gateway.
    cp_reader : ControlPlaneReader
        Read-only SQLite Control Plane gateway.

    Returns
    -------
    PublicationConsistencyReport
        Structured verdict (`VERIFIED`, `LEGACY_UNTRACKED`, `INCONSISTENT`, or `UNAVAILABLE`).
    """
    if (
        duckdb_reader.get_state() != WarehouseState.AVAILABLE
        or cp_reader.get_state() != ControlPlaneState.AVAILABLE
    ):
        return PublicationConsistencyReport(
            status=PublicationStatus.UNAVAILABLE,
            reason="Warehouse or Control Plane is unavailable for publication verification.",
        )

    try:
        has_pub_table = duckdb_reader.table_exists("meta", "m_Publication_State")
    except PFETLDataAccessError as exc:
        return _inconsistent(
            f"Unable to inspect meta.m_Publication_State existence: {exc}",
        )

    if not has_pub_table:
        return PublicationConsistencyReport(
            status=PublicationStatus.LEGACY_UNTRACKED,
            reason=(
                "Warehouse does not contain meta.m_Publication_State; "
                "using legacy untracked compatibility mode."
            ),
        )

    latest_pub = _read_latest_duckdb_publication(duckdb_reader)
    if isinstance(latest_pub, PublicationConsistencyReport):
        return latest_pub

    duck_run_id, duck_pub_at, duck_status = latest_pub
    return _verify_against_control_plane(cp_reader, duck_run_id, duck_pub_at, duck_status)
