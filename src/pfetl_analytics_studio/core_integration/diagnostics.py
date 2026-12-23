"""Read-only diagnostics runner and local folder helpers for the Pipeline Console.

Owns
----
- Fast local readiness inspection (store presence, sizes, lock state, folder paths).
- Native OS folder opening for Database, Logs, and Config directories.
- On-demand execution of read-only Core CLI commands (`doctor`, `status`, `info`)
  under the centralized hidden-console subprocess policy.
- Best-effort summary parsing of `pfetl doctor` output while preserving full output.

Does not own
------------
- Config editing, snapshot/restore, or pipeline execution (owned by Core / `service.py`).
- NiceGUI rendering (owned by `ui/core_integration.py`).
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pfetl_analytics_studio.core_integration.models import CoreCommand
from pfetl_analytics_studio.core_integration.process import run_bounded_probe
from pfetl_analytics_studio.data import probe_pipeline_lock
from pfetl_analytics_studio.profile import PFETLProfile

DiagnosticKind = Literal["doctor", "status", "info"]

_ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
_DOCTOR_OVERALL_RE = re.compile(
    r"Overall Diagnostic Result:\s*(PASS|WARN|FAIL)\s*\((\d+)\s*passed,\s*(\d+)\s*warnings?,\s*(\d+)\s*failures?\)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ProfileFolders:
    """Resolved local folder destinations associated with the active PFETL profile."""

    database_dir: Path | None
    logs_dir: Path | None
    config_dir: Path | None


@dataclass(frozen=True)
class LocalReadinessSnapshot:
    """Fast local-only readiness snapshot computed without invoking Core CLI."""

    is_locked: bool
    duckdb_exists: bool
    duckdb_size_bytes: int | None
    sqlite_exists: bool
    sqlite_size_bytes: int | None
    folders: ProfileFolders


@dataclass(frozen=True)
class DoctorSummary:
    """Parsed high-level summary extracted from `pfetl doctor` CLI output."""

    overall_status: str
    passed_count: int = 0
    warn_count: int = 0
    failed_count: int = 0


@dataclass(frozen=True)
class ParsedDiagnosticTable:
    """Structured table extracted from Rich CLI box-drawing output."""

    title: str
    headers: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class DiagnosticRunResult:
    """Captured result from executing a read-only Core diagnostic CLI subcommand."""

    kind: DiagnosticKind
    exit_code: int | None
    duration_seconds: float
    output: str
    error_message: str = ""
    doctor_summary: DoctorSummary | None = None
    tables: tuple[ParsedDiagnosticTable, ...] = ()

    @property
    def ok(self) -> bool:
        """Return True when the diagnostic subcommand exited cleanly without timeout."""
        return not self.error_message and self.exit_code == 0


def format_byte_size(num_bytes: int | None) -> str:
    """Format a byte count into a concise human-readable label."""
    if num_bytes is None:
        return "N/A"
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    if num_bytes < 1024 * 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.2f} MB"
    return f"{num_bytes / (1024 * 1024 * 1024):.2f} GB"


def _file_size_or_none(path: Path) -> tuple[bool, int | None]:
    """Return `(exists, size_bytes)` safely without raising OS errors."""
    try:
        if not path.is_file():
            return False, None
        return True, int(path.stat().st_size)
    except OSError:
        return False, None


def resolve_profile_folders(profile: PFETLProfile) -> ProfileFolders:
    """Resolve Database, Logs, and Config directories for an active profile."""
    db_dir = profile.target_db_base_path if profile.target_db_base_path.exists() else None
    cfg_dir = profile.settings_path.parent if profile.settings_path.parent.exists() else None

    logs_dir: Path | None = None
    candidates: tuple[Path | None, ...] = (
        profile.logs_path,
        profile.target_db_base_path / "logs" / "runs",
        profile.target_db_base_path / "logs",
    )
    for candidate in candidates:
        if candidate is not None and candidate.exists() and candidate.is_dir():
            logs_dir = candidate
            break

    return ProfileFolders(database_dir=db_dir, logs_dir=logs_dir, config_dir=cfg_dir)


def inspect_local_readiness(profile: PFETLProfile | None) -> LocalReadinessSnapshot:
    """Compute instant local file and lock readiness for the Pipeline Console."""
    if profile is None:
        return LocalReadinessSnapshot(
            is_locked=False,
            duckdb_exists=False,
            duckdb_size_bytes=None,
            sqlite_exists=False,
            sqlite_size_bytes=None,
            folders=ProfileFolders(database_dir=None, logs_dir=None, config_dir=None),
        )
    duck_ok, duck_sz = _file_size_or_none(profile.duckdb_path)
    cp_ok, cp_sz = _file_size_or_none(profile.control_plane_path)
    return LocalReadinessSnapshot(
        is_locked=probe_pipeline_lock(profile.lock_path),
        duckdb_exists=duck_ok,
        duckdb_size_bytes=duck_sz,
        sqlite_exists=cp_ok,
        sqlite_size_bytes=cp_sz,
        folders=resolve_profile_folders(profile),
    )


def open_local_folder(folder_path: Path | None) -> tuple[bool, str]:
    """Open an existing local directory in the native platform file manager."""
    if folder_path is None:
        return False, "Folder path is not available for this profile."
    if not folder_path.exists() or not folder_path.is_dir():
        return False, f"Folder does not exist: '{folder_path}'."
    try:
        if sys.platform == "win32" and hasattr(os, "startfile"):
            os.startfile(str(folder_path))  # noqa: S606
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(folder_path)], shell=False)  # pylint: disable=consider-using-with
        else:
            subprocess.Popen(["xdg-open", str(folder_path)], shell=False)  # pylint: disable=consider-using-with
    except OSError as exc:
        return False, f"Unable to open folder: {exc}"
    return True, f"Opened {folder_path.name}."


def parse_doctor_summary(raw_output: str) -> DoctorSummary | None:
    """Extract overall status and counts from `pfetl doctor` output if present."""
    clean = _ANSI_RE.sub("", raw_output)
    match = _DOCTOR_OVERALL_RE.search(clean)
    if match is None:
        return None
    return DoctorSummary(
        overall_status=match.group(1).upper(),
        passed_count=int(match.group(2)),
        warn_count=int(match.group(3)),
        failed_count=int(match.group(4)),
    )


def _parse_panel_block(title: str, block_lines: list[str]) -> ParsedDiagnosticTable | None:
    """Parse a titled Rich `Panel` containing `Key: Value` lines into a 2-column table."""
    rows: list[tuple[str, ...]] = []
    for line in block_lines:
        if line.startswith(("┗", "└")):
            break
        if not line.startswith(("┃", "│")):
            continue
        inner = line.strip().strip("┃│").strip()
        if ":" in inner:
            key, val = inner.split(":", 1)
            rows.append((key.strip(), val.strip()))
    if not rows:
        return None
    return ParsedDiagnosticTable(title=title, headers=("Property", "Value"), rows=tuple(rows))


def _extract_panel_title(border_line: str) -> str:
    """Extract inline title text from a Rich panel top border line."""
    stripped = border_line.strip().strip("┏┌┓┐━─ ")
    return stripped.strip()


def parse_rich_tables(raw_output: str) -> tuple[ParsedDiagnosticTable, ...]:
    """Parse Rich box-drawing tables and titled panels into structured records."""
    clean = _ANSI_RE.sub("", raw_output)
    lines = clean.splitlines()
    tables: list[ParsedDiagnosticTable] = []

    idx = 0
    last_non_empty = ""
    while idx < len(lines):
        stripped = lines[idx].strip()
        is_table_top = stripped.startswith(("┏", "┌")) and ("┳" in stripped or "┬" in stripped)
        is_panel_top = stripped.startswith(("┏", "┌")) and not is_table_top
        if is_table_top or is_panel_top:
            title = (
                _extract_panel_title(stripped)
                if is_panel_top
                else (last_non_empty if not last_non_empty.startswith(("┗", "└", "│", "┃")) else "")
            )
            if title.lower().startswith("pfetl v"):
                title = ""
            raw_block: list[str] = []
            idx += 1
            while idx < len(lines):
                row_line = lines[idx].strip()
                raw_block.append(row_line)
                if row_line.startswith(("┗", "└")):
                    idx += 1
                    break
                idx += 1

            parsed = (
                _parse_panel_block(title, raw_block)
                if is_panel_top
                else _parse_single_rich_table(title, raw_block)
            )
            if parsed is not None:
                tables.append(parsed)
            last_non_empty = ""
            continue

        if stripped:
            last_non_empty = stripped
        idx += 1

    return tuple(tables)


def _split_box_cells(row_line: str) -> list[str]:
    """Split a single Rich table content line on box-drawing vertical bars."""
    sep = "┃" if "┃" in row_line else "│"
    inner = row_line.strip().strip(sep)
    return [cell.strip() for cell in inner.split(sep)]


def _merge_cell_lines(current_cells: list[str], parts: list[str]) -> list[str]:
    """Append wrapped continuation line fragments onto the current row's cells."""
    width = max(len(current_cells), len(parts))
    padded_cur = current_cells + [""] * (width - len(current_cells))
    padded_new = parts + [""] * (width - len(parts))
    merged: list[str] = []
    for prev, nxt in zip(padded_cur, padded_new, strict=True):
        if prev and nxt:
            merged.append(f"{prev} {nxt}")
        else:
            merged.append(prev or nxt)
    return merged


def _parse_single_rich_table(
    title: str,
    block_lines: list[str],
) -> ParsedDiagnosticTable | None:
    """Convert lines inside a Rich table frame into headers and merged data rows.

    Rich emits a horizontal divider only after the header row (not between every data
    row). Inside the body, a new row starts whenever any non-first column is populated;
    lines with only column 0 or wrapped details merge into the preceding row.
    """
    headers: list[str] = []
    rows: list[tuple[str, ...]] = []
    current_cells: list[str] | None = None
    in_header = True

    for line in block_lines:
        if not line:
            continue
        if line.startswith(("┡", "┣", "├", "╞", "━", "─")):
            if in_header and current_cells is not None:
                headers = [c.strip() for c in current_cells]
                current_cells = None
                in_header = False
            elif current_cells is not None and any(c.strip() for c in current_cells):
                rows.append(tuple(c.strip() for c in current_cells))
                current_cells = None
            continue
        if line.startswith(("┗", "└")):
            if current_cells is not None and any(c.strip() for c in current_cells):
                rows.append(tuple(c.strip() for c in current_cells))
            break
        if line.startswith(("┃", "│")):
            parts = _split_box_cells(line)
            if in_header:
                current_cells = (
                    parts if current_cells is None else _merge_cell_lines(current_cells, parts)
                )
                continue

            is_doctor_style = len(headers) >= 4 and len(parts) >= 2
            starts_new_row = (
                (parts[1].strip().upper() in {"PASS", "WARN", "FAIL"})
                if is_doctor_style
                else (len(parts) >= 2 and bool(parts[0].strip()) and bool(parts[1].strip()))
            )

            if current_cells is None:
                current_cells = parts
            elif starts_new_row:
                rows.append(tuple(c.strip() for c in current_cells))
                current_cells = parts
            else:
                current_cells = _merge_cell_lines(current_cells, parts)

    if not headers and not rows:
        return None
    if not headers and rows:
        return ParsedDiagnosticTable(title=title, headers=(), rows=tuple(rows))
    return ParsedDiagnosticTable(title=title, headers=tuple(headers), rows=tuple(rows))


def run_core_diagnostic(
    command: CoreCommand,
    kind: DiagnosticKind,
    profile: PFETLProfile,
    *,
    timeout_seconds: float = 45.0,
) -> DiagnosticRunResult:
    """Execute a read-only Core diagnostic CLI subcommand and return cleaned output."""
    argv: list[str] = [
        *command.argv_prefix,
        kind,
        "--config",
        str(profile.settings_path.resolve()),
    ]
    if kind == "doctor":
        argv.extend(["--rules", str(profile.rules_path.resolve())])

    t0 = time.monotonic()
    probe = run_bounded_probe(
        argv,
        timeout_seconds=timeout_seconds,
        max_output_bytes=65536,
        extra_env={"COLUMNS": "180"},
    )
    elapsed = max(0.0, time.monotonic() - t0)
    combined = probe.stdout if probe.stdout.strip() else probe.stderr
    if probe.stdout.strip() and probe.stderr.strip():
        combined = f"{probe.stdout.rstrip()}\n\n{probe.stderr.rstrip()}"
    cleaned = _ANSI_RE.sub("", combined).strip()

    summary = parse_doctor_summary(cleaned) if kind == "doctor" else None
    tables = parse_rich_tables(cleaned)
    return DiagnosticRunResult(
        kind=kind,
        exit_code=probe.exit_code,
        duration_seconds=elapsed,
        output=cleaned,
        error_message=probe.error_message,
        doctor_summary=summary,
        tables=tables,
    )
