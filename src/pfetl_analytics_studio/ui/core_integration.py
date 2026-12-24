"""NiceGUI controls, setup dialog, and busy progress shell for Core execution integration.

Owns
----
- Compact shell header buttons for Run Pipeline, Open Core, and Core executable setup.
- Executable discovery/validation dialog with bounded history management.
- Progress-only busy shell streaming sanitized live CLI output during delegated runs.
- Concise terminal outcome banner linking to Operations diagnostics.

Does not own
------------
- Subprocess lifecycle, locking, or publication verification (owned by `core_integration`).
- Direct DuckDB, Control Plane, or analytical SQL queries.
"""

from __future__ import annotations

import html
import subprocess
import sys
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from nicegui import run, ui

from pfetl_analytics_studio.core_integration import (
    CapabilityStatus,
    CoordinatorSnapshot,
    CoordinatorState,
    CoreBundleError,
    CoreCapability,
    CoreCommand,
    CorePreferenceRepository,
    CoreRefreshCoordinator,
    CoreSelection,
    DiagnosticKind,
    DiagnosticRunResult,
    LaunchKind,
    LogSeverity,
    ParsedDiagnosticTable,
    ResolutionMode,
    TerminalOutcome,
    build_subprocess_creation_flags,
    discover_core_executables,
    format_byte_size,
    inspect_local_readiness,
    open_local_folder,
    probe_command_capabilities,
    resolve_core_candidates,
    resolve_profile_folders,
    run_core_diagnostic,
)
from pfetl_analytics_studio.profile import PFETLProfile
from pfetl_analytics_studio.ui.cards import BadgeTone, status_badge
from pfetl_analytics_studio.ui.theme import StudioColor

_MODE_LABELS: dict[ResolutionMode, str] = {
    ResolutionMode.AUTOMATIC: "Automatic (recommended)",
    ResolutionMode.GLOBAL_CLI: "Global package / CLI (pfetl)",
    ResolutionMode.EXPLICIT_FILE: "Choose executable file",
    ResolutionMode.PYTHON_ENV: "Installed Python environment",
    ResolutionMode.BUNDLED_PORTABLE: "Bundled / portable Core",
    ResolutionMode.DEV_CHECKOUT: "Sibling development checkout",
}


def pick_native_core_executable(
    title: str = "Select PFETL Core Executable",
    initial_path: str = "",
) -> tuple[str | None, bool]:
    """Open the native OS file chooser for selecting a local PFETL Core executable."""
    start_dir = Path.cwd()
    cleaned = initial_path.strip().strip('"').strip("'")
    if cleaned:
        candidate = Path(cleaned)
        if candidate.is_dir():
            start_dir = candidate
        elif candidate.parent.exists() and candidate.parent.is_dir():
            start_dir = candidate.parent

    if sys.platform == "win32":
        filetypes = "[('Core Executable', '*.exe'), ('All files', '*.*')]"
    else:
        filetypes = "[('All files', '*.*')]"

    script = (
        "import sys, tkinter as tk; from tkinter import filedialog; "
        "r = tk.Tk(); r.withdraw(); r.attributes('-topmost', True); r.update(); "
        f"p = filedialog.askopenfilename(parent=r, title=sys.argv[1], initialdir=sys.argv[2], "
        f"filetypes={filetypes}); r.destroy(); print(p or '')"
    )
    try:
        if sys.platform == "win32":
            proc = subprocess.run(
                [sys.executable, "-c", script, title, str(start_dir)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
                creationflags=build_subprocess_creation_flags(LaunchKind.PROBE),
            )
        else:
            proc = subprocess.run(
                [sys.executable, "-c", script, title, str(start_dir)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
    except OSError:
        return None, False
    if proc.returncode != 0:
        return None, False
    chosen = proc.stdout.strip()
    return (chosen or None), True


def _render_history_entries(
    pref_repo: CorePreferenceRepository,
    *,
    mode_select: ui.select,
    path_input: ui.input,
    on_changed: Callable[[], object],
) -> None:
    """Render remembered Core executables with missing indicators and remove actions."""
    current_prefs = pref_repo.load()
    if not current_prefs.history:
        return
    with (
        ui.column()
        .classes("w-full gap-1.5 pt-2 border-t")
        .style(f"border-color: {StudioColor.BORDER}")
    ):
        with ui.row().classes("w-full items-center justify-between"):
            ui.label("Remembered Executables").classes("text-xs font-semibold").style(
                f"color: {StudioColor.MUTED}"
            )

            def _clear_hist() -> None:
                pref_repo.clear_history()
                on_changed()

            ui.button("Clear History", on_click=_clear_hist).props(
                "flat dense no-caps size=xs color=grey-5"
            )
        for entry in current_prefs.history:
            exists = Path(entry.path).is_file()
            with ui.row().classes("w-full items-center justify-between gap-2 no-wrap"):
                with ui.column().classes("gap-0 min-w-0 flex-1"):
                    ui.label(f"{entry.version or 'Unknown'} · {entry.source}").classes(
                        "text-xs font-medium truncate"
                    )
                    ui.label(entry.path).classes("text-[11px] font-mono truncate").style(
                        f"color: {StudioColor.DIM}"
                    )
                with ui.row().classes("items-center gap-1 shrink-0"):
                    if not exists:
                        status_badge("Missing", tone=BadgeTone.ERROR, outline=True)

                    def _use_entry(e_path: str = entry.path) -> None:
                        mode_select.set_value(ResolutionMode.EXPLICIT_FILE.value)
                        path_input.set_value(e_path)

                    def _remove_entry(
                        e_path: str = entry.path,
                        e_kind: str = entry.launch_kind_label,
                    ) -> None:
                        pref_repo.remove_history_entry(e_path, e_kind)
                        on_changed()

                    ui.button("Use", on_click=_use_entry).props(
                        "flat dense no-caps size=xs color=primary"
                    )
                    ui.button(icon="delete_outline", on_click=_remove_entry).props(
                        "flat round dense size=xs color=negative"
                    )


def _render_executable_status_card(
    status_card: ui.column,
    *,
    cmd: CoreCommand | None,
    cap: CoreCapability | None,
    save_btn: ui.button,
) -> None:
    """Populate the executable validation summary card and toggle Save button state."""
    status_card.clear()
    with status_card:
        if cmd is None or cap is None:
            ui.label("No validated executable selected yet.").classes("text-xs italic").style(
                f"color: {StudioColor.MUTED}"
            )
            save_btn.disable()
            return
        with ui.row().classes("w-full items-center justify-between gap-2 flex-wrap"):
            ui.label(f"Source: {cmd.source} ({cmd.launch_kind_label})").classes(
                "text-xs font-semibold"
            )
            with ui.row().classes("items-center gap-1.5"):
                tone = (
                    BadgeTone.SUCCESS
                    if cap.status == CapabilityStatus.SUPPORTED
                    else BadgeTone.ERROR
                )
                status_badge(
                    cap.version.format() if cap.version else cap.status.value.upper(),
                    tone=tone,
                )
                status_badge(
                    "Run OK" if cap.can_run else "No Run",
                    tone=BadgeTone.SUCCESS if cap.can_run else BadgeTone.ERROR,
                    outline=True,
                )
                status_badge(
                    "Exact GUI OK" if cap.can_open_exact_gui else "No Exact GUI",
                    tone=BadgeTone.SUCCESS if cap.can_open_exact_gui else BadgeTone.WARNING,
                    outline=True,
                )
        ui.label(cmd.executable_path).classes("text-xs font-mono break-all").style(
            f"color: {StudioColor.MUTED}"
        )
        ui.label(f"Checked: {cap.checked_at.strftime('%Y-%m-%d %H:%M:%S UTC')}").classes(
            "text-[11px]"
        ).style(f"color: {StudioColor.DIM}")
        if cap.reason:
            ui.label(cap.reason).classes("text-xs").style(
                f"color: {StudioColor.WARNING if cap.can_run else StudioColor.ERROR}"
            )
        if cap.status == CapabilityStatus.SUPPORTED and cap.can_run:
            save_btn.enable()
        else:
            save_btn.disable()


_SEVERITY_COLORS: dict[str, str] = {
    LogSeverity.STEP.value: "#38BDF8",
    LogSeverity.SUCCESS.value: "#4ADE80",
    LogSeverity.PROGRESS.value: "#60A5FA",
    LogSeverity.SKIP.value: "#FBBF24",
    LogSeverity.WARNING.value: "#F59E0B",
    LogSeverity.FAILURE.value: "#F87171",
    LogSeverity.RECOVERY.value: "#C084FC",
    LogSeverity.INFO.value: "#CBD5E1",
}


def _render_folder_buttons(profile: PFETLProfile | None) -> None:
    """Render quick Database, Logs, and Config folder opener buttons."""
    if profile is None:
        return
    folders = resolve_profile_folders(profile)
    for label, icon_name, target in (
        ("Database Folder", "storage", folders.database_dir),
        ("Logs Folder", "article", folders.logs_dir),
        ("Config Folder", "folder_open", folders.config_dir),
    ):

        def _make_opener(dest: Path | None) -> Callable[[], None]:
            def _open() -> None:
                ok, msg = open_local_folder(dest)
                ui.notify(msg, type="positive" if ok else "warning")

            return _open

        btn = ui.button(label, icon=icon_name, on_click=_make_opener(target)).props(
            "outline dense size=sm no-caps color=grey-4"
        )
        if target is None:
            btn.disable()
        with btn:
            ui.tooltip(str(target) if target else f"{label} not found")


def _render_readiness_tile(
    title: str,
    value: str,
    *,
    tone_color: str | None = None,
    subtitle: str = "",
) -> None:
    """Render a compact status tile inside the Pipeline Console dialog."""
    with (
        ui.column()
        .classes("p-3 rounded-lg border gap-0.5 min-w-0")
        .style(f"background-color: {StudioColor.SIDEBAR}; border-color: {StudioColor.BORDER}")
    ):
        ui.label(title).classes("text-[10px] font-semibold uppercase tracking-wide").style(
            f"color: {StudioColor.DIM}"
        )
        ui.label(value).classes("text-sm font-bold truncate").style(
            f"color: {tone_color or StudioColor.TEXT}"
        )
        if subtitle:
            ui.label(subtitle).classes("text-[11px] font-mono truncate").style(
                f"color: {StudioColor.MUTED}"
            )


def _status_badge_tone(value: str) -> BadgeTone:
    """Map diagnostic status keywords to semantic Studio badge tones."""
    upper = value.strip().upper()
    if upper in {"PASS", "OK", "IDLE", "IDLE (FREE)", "SUCCESS", "YES"}:
        return BadgeTone.SUCCESS
    if upper in {"WARN", "WARNING", "NOT_REQUIRED"}:
        return BadgeTone.WARNING
    if upper in {"FAIL", "FAILED", "LOCKED", "NO"}:
        return BadgeTone.ERROR
    return BadgeTone.INFO


def _render_doctor_checks_list(table: ParsedDiagnosticTable) -> None:
    """Render `pfetl doctor` checks as clean native NiceGUI rows with status pills."""
    with ui.column().classes("w-full gap-1.5 max-h-[380px] overflow-y-auto pr-1"):
        for row in table.rows:
            component = row[0] if len(row) > 0 else ""
            status = row[1] if len(row) > 1 else ""
            details = row[2] if len(row) > 2 else ""
            remediation = row[3] if len(row) > 3 else ""
            has_remedy = bool(remediation and remediation != "—")
            border_color = (
                StudioColor.ERROR
                if status.upper() == "FAIL"
                else (StudioColor.WARNING if status.upper() == "WARN" else StudioColor.BORDER)
            )
            with (
                ui.row()
                .classes("w-full items-start gap-3 px-3.5 py-2.5 rounded-lg border no-wrap")
                .style(f"background-color: {StudioColor.SIDEBAR}; border-color: {border_color};")
            ):
                with ui.row().classes("w-[72px] shrink-0 pt-0.5"):
                    status_badge(status.upper() or "INFO", tone=_status_badge_tone(status))
                with ui.column().classes("gap-0.5 flex-1 min-w-0"):
                    ui.label(component).classes("text-xs font-semibold")
                    if details:
                        ui.label(details).classes("text-xs break-words").style(
                            f"color: {StudioColor.MUTED}"
                        )
                    if has_remedy:
                        ui.label(f"Action: {remediation}").classes("text-xs break-words").style(
                            f"color: {StudioColor.WARNING}"
                        )


def _render_native_diagnostic_card(table: ParsedDiagnosticTable) -> None:
    """Render a parsed diagnostic key/value or multi-column table as a native card."""
    badge_tokens = {
        "PASS",
        "WARN",
        "FAIL",
        "SUCCESS",
        "FAILED",
        "IDLE",
        "IDLE (FREE)",
        "LOCKED",
        "NOT_REQUIRED",
    }
    with (
        ui.column()
        .classes("w-full p-3.5 rounded-lg border gap-2")
        .style(f"background-color: {StudioColor.SIDEBAR}; border-color: {StudioColor.BORDER}")
    ):
        if table.title:
            ui.label(table.title).classes("text-[11px] font-bold uppercase tracking-wider").style(
                f"color: {StudioColor.DIM}"
            )

        if len(table.headers) == 2:
            with ui.column().classes("w-full gap-1.5"):
                for row in table.rows:
                    key = row[0] if len(row) > 0 else ""
                    val = row[1] if len(row) > 1 else ""
                    with ui.row().classes("w-full items-start justify-between gap-4 no-wrap"):
                        ui.label(key).classes("text-xs font-medium shrink-0 min-w-[140px]").style(
                            f"color: {StudioColor.MUTED}"
                        )
                        if val.strip().upper() in badge_tokens:
                            status_badge(val, tone=_status_badge_tone(val))
                        else:
                            ui.label(val).classes(
                                "text-xs font-mono text-right break-all flex-1 min-w-0"
                            )
        else:
            with ui.column().classes("w-full gap-1"):
                if table.headers:
                    with (
                        ui.row()
                        .classes("w-full items-center gap-3 pb-1 border-b")
                        .style(f"border-color: {StudioColor.BORDER}")
                    ):
                        for h_idx, header in enumerate(table.headers):
                            cls = (
                                "text-[10px] font-semibold uppercase tracking-wide flex-1 min-w-0"
                                if h_idx == 0
                                else "text-[10px] font-semibold uppercase tracking-wide "
                                "w-[110px] text-right shrink-0"
                            )
                            ui.label(header).classes(cls).style(f"color: {StudioColor.DIM}")
                for row in table.rows:
                    with ui.row().classes("w-full items-center gap-3 py-1 no-wrap"):
                        for c_idx, cell in enumerate(row):
                            if c_idx == 0:
                                ui.label(cell).classes(
                                    "text-xs font-medium flex-1 min-w-0 truncate"
                                )
                            elif cell.strip().upper() in {"PASS", "WARN", "FAIL", "YES", "NO"}:
                                with ui.row().classes("w-[110px] justify-end shrink-0"):
                                    status_badge(cell, tone=_status_badge_tone(cell))
                            else:
                                ui.label(cell).classes(
                                    "text-xs font-mono w-[110px] text-right shrink-0"
                                ).style(f"color: {StudioColor.MUTED}")


def _render_diagnostic_output_panel(
    container: ui.column,
    result: DiagnosticRunResult | None,
    *,
    running_kind: DiagnosticKind | None = None,
) -> None:
    """Render structured diagnostic results using pure native NiceGUI cards and rows."""
    container.clear()
    with container:
        if running_kind is not None:
            with (
                ui.row()
                .classes("w-full items-center gap-3 p-4 rounded-lg border")
                .style(
                    f"background-color: {StudioColor.SIDEBAR}; border-color: {StudioColor.BORDER}"
                )
            ):
                ui.spinner(size="sm", color="primary")
                ui.label(f"Running `pfetl {running_kind}` via hidden console…").classes(
                    "text-xs"
                ).style(f"color: {StudioColor.MUTED}")
            return
        if result is None:
            ui.label(
                "Run Doctor, Check Status, or System Info above to inspect live Core diagnostics."
            ).classes("text-xs italic py-2").style(f"color: {StudioColor.DIM}")
            return

        tone = BadgeTone.SUCCESS if result.ok else BadgeTone.ERROR
        if result.doctor_summary is not None:
            if result.doctor_summary.overall_status == "WARN":
                tone = BadgeTone.WARNING
            elif result.doctor_summary.overall_status == "FAIL":
                tone = BadgeTone.ERROR
            else:
                tone = BadgeTone.SUCCESS

        with ui.row().classes("w-full items-center justify-between gap-2 flex-wrap"):
            with ui.row().classes("items-center gap-2"):
                status_badge(
                    result.doctor_summary.overall_status
                    if result.doctor_summary is not None
                    else ("OK" if result.ok else f"EXIT {result.exit_code}"),
                    tone=tone,
                )
                ui.label(f"pfetl {result.kind}").classes("text-xs font-mono font-semibold")
                if result.doctor_summary is not None:
                    ds = result.doctor_summary
                    ui.label(
                        f"{ds.passed_count} pass · {ds.warn_count} warn · {ds.failed_count} fail"
                    ).classes("text-xs").style(f"color: {StudioColor.MUTED}")
            ui.label(f"{result.duration_seconds:.1f}s").classes("text-xs font-mono").style(
                f"color: {StudioColor.DIM}"
            )

        if result.error_message:
            ui.label(result.error_message).classes("text-xs").style(f"color: {StudioColor.ERROR}")

        if result.tables:
            if result.kind == "doctor" and len(result.tables) == 1:
                _render_doctor_checks_list(result.tables[0])
            else:
                with ui.grid(columns=2).classes(
                    "w-full gap-2.5 max-h-[380px] overflow-y-auto pr-1"
                ):
                    for tbl in result.tables:
                        _render_native_diagnostic_card(tbl)
        else:
            escaped = html.escape(result.output or "(no output)")
            ui.html(escaped, sanitize=False).classes(
                "w-full max-h-[340px] overflow-y-auto p-3 rounded-lg border font-mono text-xs"
            ).style(
                f"background-color: {StudioColor.SIDEBAR}; "
                f"border-color: {StudioColor.BORDER}; "
                "white-space: pre-wrap; word-break: break-word;"
            )


def open_pipeline_console_dialog(
    coordinator: CoreRefreshCoordinator,
    pref_repo: CorePreferenceRepository,
    profile: PFETLProfile | None,
    *,
    active_path: str,
    published_core_version: str | None = None,
    latest_run_summary: str | None = None,
) -> None:
    """Open the Pipeline Control & Diagnostics Console before starting a run."""
    is_pinned = coordinator.is_parent_pinned
    saved_selection = None if is_pinned else pref_repo.load().active_selection
    selection = coordinator.resolve_effective_selection(saved_selection)
    readiness = inspect_local_readiness(profile)
    run_reason = coordinator.get_run_disabled_reason(profile, selection)

    dialog = ui.dialog()
    with (
        dialog,
        ui.card()
        .classes("studio-card p-6 rounded-xl gap-4")
        .style("width: 92vw; max-width: 1200px;"),
    ):
        with ui.row().classes("w-full items-center justify-between gap-2 flex-wrap"):
            with ui.row().classes("items-center gap-2.5"):
                ui.icon("rocket_launch", size="sm").style(f"color: {StudioColor.ACCENT}")
                with ui.column().classes("gap-0"):
                    ui.label("Pipeline Control & Diagnostics").classes("text-lg font-semibold")
                    ui.label(
                        profile.label if profile is not None else "No active profile connected"
                    ).classes("text-xs").style(f"color: {StudioColor.MUTED}")
            with ui.row().classes("items-center gap-2"):
                if selection and selection.capability.version:
                    status_badge(
                        f"Core {selection.capability.version.format()}",
                        tone=BadgeTone.INFO,
                    )
                if is_pinned:
                    status_badge("Hosted", tone=BadgeTone.SUCCESS, outline=True)
                ui.button(icon="close", on_click=dialog.close).props("flat round dense color=white")

        with ui.grid(columns=4).classes("w-full gap-2.5"):
            _render_readiness_tile(
                "Pipeline Lock",
                "LOCKED" if readiness.is_locked else "IDLE",
                tone_color=StudioColor.ERROR if readiness.is_locked else StudioColor.SUCCESS,
                subtitle="pipeline.lock",
            )
            _render_readiness_tile(
                "DuckDB Warehouse",
                format_byte_size(readiness.duckdb_size_bytes)
                if readiness.duckdb_exists
                else "Missing",
                tone_color=StudioColor.TEXT if readiness.duckdb_exists else StudioColor.ERROR,
                subtitle=profile.duckdb_path.name if profile else "",
            )
            _render_readiness_tile(
                "Control Plane",
                format_byte_size(readiness.sqlite_size_bytes)
                if readiness.sqlite_exists
                else "Missing",
                tone_color=StudioColor.TEXT if readiness.sqlite_exists else StudioColor.ERROR,
                subtitle=profile.control_plane_path.name if profile else "",
            )
            _render_readiness_tile(
                "Latest Run",
                latest_run_summary or "None",
                subtitle=(
                    f"Core {published_core_version}" if published_core_version else "No version"
                ),
            )

        with ui.row().classes("w-full items-center justify-between gap-2 flex-wrap"):
            with ui.row().classes("items-center gap-2 flex-wrap"):
                _render_folder_buttons(profile)

        diag_container = ui.column().classes("w-full gap-2")
        _render_diagnostic_output_panel(diag_container, None)

        can_diag = profile is not None and selection is not None and not coordinator.is_busy

        def _make_diag_runner(kind: DiagnosticKind) -> Callable[[], object]:
            async def _run() -> None:
                if profile is None or selection is None:
                    return
                if coordinator.is_busy:
                    ui.notify(
                        "Diagnostics are paused while a pipeline refresh is in progress.",
                        type="warning",
                    )
                    return

                active_profile = profile
                active_selection = selection

                def _execute_leased(
                    bound_sel: CoreSelection = active_selection,
                    bound_prof: PFETLProfile = active_profile,
                ) -> DiagnosticRunResult | None:
                    with coordinator.operation_lease() as admitted:
                        if not admitted:
                            return None
                        return run_core_diagnostic(bound_sel.command, kind, bound_prof)

                _render_diagnostic_output_panel(diag_container, None, running_kind=kind)
                result = await run.io_bound(_execute_leased)
                if result is None:
                    ui.notify(
                        "Diagnostics could not start because a pipeline refresh began.",
                        type="warning",
                    )
                    _render_diagnostic_output_panel(diag_container, None)
                    return
                _render_diagnostic_output_panel(diag_container, result)

            return _run

        with ui.row().classes("w-full items-center gap-2 flex-wrap"):
            for diag_kind, label, icon_name in (
                ("doctor", "Run Doctor", "medical_services"),
                ("status", "Check Status", "monitor_heart"),
                ("info", "System Info", "info"),
            ):
                btn = ui.button(
                    label,
                    icon=icon_name,
                    on_click=_make_diag_runner(diag_kind),  # type: ignore[arg-type]
                ).props("outline dense size=sm no-caps color=primary")
                if not can_diag:
                    btn.disable()

        if can_diag:
            ui.timer(0.05, _make_diag_runner("doctor"), once=True)

        if run_reason is not None:
            ui.label(run_reason).classes("text-xs px-3 py-2 rounded-lg border").style(
                f"background-color: #1F1712; border-color: {StudioColor.WARNING}; "
                f"color: {StudioColor.WARNING}"
            )

        with (
            ui.row()
            .classes("w-full items-center justify-between pt-3 border-t gap-2 flex-wrap")
            .style(f"border-color: {StudioColor.BORDER}")
        ):
            with ui.row().classes("items-center gap-2 flex-wrap"):
                ui.button(
                    "Core Setup",
                    icon="verified_user" if is_pinned else "tune",
                    on_click=lambda: open_core_setup_dialog(
                        pref_repo,
                        coordinator=coordinator,
                        published_core_version=published_core_version,
                        on_saved=lambda: ui.navigate.to(active_path),
                    ),
                ).props("flat dense size=sm no-caps color=grey-4")
                if coordinator.can_focus_parent_window:
                    ui.button(
                        "Switch to Core",
                        icon="open_in_new",
                        on_click=lambda: ui.notify(
                            coordinator.focus_parent_core().message,
                            type="info",
                        ),
                    ).props("flat dense size=sm no-caps color=grey-4")
                else:
                    open_reason = coordinator.get_open_core_disabled_reason(profile, selection)
                    open_btn = ui.button(
                        "Open Core",
                        icon="open_in_new",
                        on_click=lambda: ui.notify(
                            coordinator.open_core_desktop(profile, selection).message,
                            type="info",
                        ),
                    ).props("flat dense size=sm no-caps color=grey-4")
                    if open_reason is not None:
                        open_btn.disable()

            with ui.row().classes("items-center gap-2"):
                ui.button("Close", on_click=dialog.close).props("flat no-caps color=grey-5")

                def _start_run() -> None:
                    res = coordinator.start_refresh(profile, selection)
                    if not res.accepted:
                        ui.notify(res.message, type="warning")
                        return
                    dialog.close()
                    ui.navigate.to(active_path)

                start_btn = ui.button(
                    "Start Pipeline Run",
                    icon="play_arrow",
                    on_click=_start_run,
                ).props("no-caps color=primary")
                if run_reason is not None:
                    start_btn.disable()

    dialog.open()


def _format_log_html(entries: tuple[tuple[str, str], ...], log_filter: str) -> str:
    """Format filtered structured narrative logs into escaped color-coded HTML."""
    filtered: list[tuple[str, str]] = []
    for sev, text in entries:
        if log_filter == "errors" and sev != LogSeverity.FAILURE.value:
            continue
        if log_filter == "steps" and sev not in {
            LogSeverity.STEP.value,
            LogSeverity.WARNING.value,
            LogSeverity.FAILURE.value,
            LogSeverity.RECOVERY.value,
            LogSeverity.SUCCESS.value,
        }:
            continue
        filtered.append((sev, text))

    if not filtered:
        return (
            "<span style='color:#64748B;'>Waiting for PFETL Core output…</span>"
            if not entries
            else "<span style='color:#64748B;'>No lines match the selected filter.</span>"
        )

    lines: list[str] = []
    for sev, text in filtered:
        color = _SEVERITY_COLORS.get(sev, "#CBD5E1")
        lines.append(f"<div style='color:{color};'>{html.escape(text)}</div>")
    return "".join(lines)


def _format_elapsed(seconds: float) -> str:
    """Format elapsed seconds as concise `MM:SS` text."""
    total = max(0, int(seconds))
    mins, secs = divmod(total, 60)
    return f"{mins:02d}:{secs:02d}"


def _open_hosted_core_info_dialog(
    coordinator: CoreRefreshCoordinator,
    *,
    published_core_version: str | None = None,
) -> None:
    """Open read-only info dialog describing the pinned launching Core host."""
    host = coordinator.parent_host
    selection = coordinator.resolve_effective_selection(None)
    err = coordinator.parent_validation_error

    dialog = ui.dialog()
    with dialog, ui.card().classes("studio-card w-[620px] max-w-full p-6 rounded-xl gap-4"):
        with ui.row().classes("w-full items-center justify-between"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("verified_user", size="sm").style(f"color: {StudioColor.ACCENT}")
                ui.label("Hosted by PFETL Core").classes("text-lg font-semibold")
            ui.button(icon="close", on_click=dialog.close).props("flat round dense color=white")

        ui.label(
            "This Studio session was launched by PFETL Core. Pipeline refreshes are locked "
            "to the launching host installation; standalone preferences are unchanged."
        ).classes("text-xs").style(f"color: {StudioColor.MUTED}")

        if published_core_version:
            ui.label(f"Active warehouse published by Core: {published_core_version}").classes(
                "text-xs"
            ).style(f"color: {StudioColor.DIM}")

        with (
            ui.column()
            .classes("w-full p-3 rounded-lg border gap-1.5")
            .style(f"background-color: {StudioColor.SIDEBAR}; border-color: {StudioColor.BORDER}")
        ):
            if host is not None:
                ui.label(f"Launch Mode: {host.mode}  |  Host PID: {host.pid or 'Unknown'}").classes(
                    "text-xs font-semibold"
                )
                ui.label(str(host.executable_path)).classes("text-xs font-mono break-all").style(
                    f"color: {StudioColor.MUTED}"
                )
            if selection is not None and selection.capability.version is not None:
                with ui.row().classes("items-center gap-1.5 pt-1"):
                    status_badge(selection.capability.version.format(), tone=BadgeTone.SUCCESS)
                    status_badge("Run OK", tone=BadgeTone.SUCCESS, outline=True)
                    status_badge("Pinned to Host", tone=BadgeTone.INFO, outline=True)
            elif err:
                ui.label(err).classes("text-xs pt-1").style(f"color: {StudioColor.ERROR}")
            else:
                ui.label("Validating launching Core executable…").classes(
                    "text-xs italic pt-1"
                ).style(f"color: {StudioColor.MUTED}")

        with (
            ui.row()
            .classes("w-full items-center justify-end gap-2 pt-2 border-t")
            .style(f"border-color: {StudioColor.BORDER}")
        ):
            if coordinator.can_focus_parent_window:

                def _focus_from_dialog() -> None:
                    result = coordinator.focus_parent_core()
                    ui.notify(result.message, type="positive" if result.accepted else "warning")

                ui.button(
                    "Switch to Core",
                    icon="open_in_new",
                    on_click=_focus_from_dialog,
                ).props("outline no-caps color=primary")
            ui.button("Close", on_click=dialog.close).props("no-caps color=primary")

    dialog.open()


def _render_discovered_core_selector(
    recent_paths: list[str],
    *,
    active_path: str | None,
    mode_select: ui.select,
    path_input: ui.input,
) -> None:
    """Render fast zero-subprocess dropdown of discovered Core installations."""
    discovered_list = discover_core_executables(recent_paths)
    if not discovered_list:
        return
    discovered_opts = {item.executable_path: item.label for item in discovered_list}

    def _on_pick_discovered(evt: object) -> None:
        val = getattr(evt, "value", None)
        if isinstance(val, str) and val.strip():
            mode_select.set_value(ResolutionMode.EXPLICIT_FILE.value)
            path_input.set_value(val.strip())

    ui.select(
        options=discovered_opts,
        value=active_path if active_path and active_path in discovered_opts else None,
        label="Discovered Core Installations (Installed, PATH, Venv, Dev)",
        on_change=_on_pick_discovered,
    ).props("dense outlined dark options-dark clearable").classes("w-full text-xs")


def _resolve_single_candidate(
    mode: ResolutionMode,
    explicit_path: str | None,
) -> tuple[CoreCommand | None, str]:
    """Resolve the first trusted candidate for `mode`, returning `(command, error_message)`."""
    try:
        candidates = resolve_core_candidates(mode, explicit_path=explicit_path)
    except CoreBundleError as exc:
        return None, str(exc)
    if not candidates:
        return None, f"No executable found for mode '{_MODE_LABELS[mode]}'."
    return candidates[0], ""


def open_core_setup_dialog(
    pref_repo: CorePreferenceRepository,
    *,
    coordinator: CoreRefreshCoordinator | None = None,
    published_core_version: str | None = None,
    on_saved: Callable[[], None] | None = None,
) -> None:
    """Open compact dialog to discover, probe, confirm, and save a Core executable."""
    if coordinator is not None and coordinator.is_parent_pinned:
        _open_hosted_core_info_dialog(
            coordinator,
            published_core_version=published_core_version,
        )
        return
    prefs = pref_repo.load()
    active_cmd = prefs.active_selection.command if prefs.active_selection else None
    active_cap = prefs.active_selection.capability if prefs.active_selection else None

    state: dict[str, object] = {
        "mode": prefs.mode,
        "candidate": active_cmd,
        "capability": active_cap,
        "probe_gen": 0,
    }

    dialog = ui.dialog()
    with dialog, ui.card().classes("studio-card w-[660px] max-w-full p-6 rounded-xl gap-4"):
        with ui.row().classes("w-full items-center justify-between"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("terminal", size="sm").style(f"color: {StudioColor.ACCENT}")
                ui.label("PFETL Core Execution Setup").classes("text-lg font-semibold")
            ui.button(icon="close", on_click=dialog.close).props("flat round dense color=white")

        if published_core_version:
            ui.label(f"Active warehouse published by Core: {published_core_version}").classes(
                "text-xs"
            ).style(f"color: {StudioColor.MUTED}")

        mode_select = (
            ui.select(
                options={m.value: label for m, label in _MODE_LABELS.items()},
                value=prefs.mode.value,
                label="Resolution Mode",
            )
            .props("dense outlined dark options-dark")
            .classes("w-full text-xs")
        )

        with ui.row().classes("w-full items-center gap-2 no-wrap"):
            path_input = (
                ui.input(
                    value=active_cmd.executable_path if active_cmd else "",
                    placeholder="Path to PFETL.exe, pfetl CLI, or Python environment",
                )
                .props("dense outlined dark hide-bottom-space")
                .classes("flex-1 font-mono text-xs")
            )

            async def _browse() -> None:
                picked, supported = await run.io_bound(
                    pick_native_core_executable,
                    "Select PFETL Core Executable",
                    str(path_input.value or ""),
                )
                if picked:
                    mode_select.set_value(ResolutionMode.EXPLICIT_FILE.value)
                    path_input.set_value(picked)
                    await _run_probe()
                elif not supported:
                    ui.notify(
                        "Native file dialog unavailable; paste the executable path directly.",
                        type="warning",
                    )

            ui.button("Browse…", icon="folder_open", on_click=_browse).props(
                "outline no-caps color=primary"
            ).classes("h-[40px] shrink-0 px-3 text-xs")

        _render_discovered_core_selector(
            [entry.path for entry in prefs.history],
            active_path=active_cmd.executable_path if active_cmd else None,
            mode_select=mode_select,
            path_input=path_input,
        )

        status_card = (
            ui.column()
            .classes("w-full p-3 rounded-lg border gap-1.5")
            .style(f"background-color: {StudioColor.SIDEBAR}; border-color: {StudioColor.BORDER}")
        )
        error_label = (
            ui.label("")
            .classes("w-full text-xs p-2.5 rounded hidden")
            .style(
                f"background-color: #1F1215; border: 1px solid {StudioColor.ERROR}; "
                f"color: {StudioColor.TEXT}"
            )
        )
        save_btn = ui.button("Save & Confirm", icon="check").props("no-caps color=primary")

        def _render_status() -> None:
            raw_cmd = state.get("candidate")
            raw_cap = state.get("capability")
            _render_executable_status_card(
                status_card,
                cmd=raw_cmd if isinstance(raw_cmd, CoreCommand) else None,
                cap=raw_cap if isinstance(raw_cap, CoreCapability) else None,
                save_btn=save_btn,
            )

        async def _run_probe() -> None:
            error_label.classes(add="hidden")
            gen = int(str(state["probe_gen"])) + 1
            state["probe_gen"] = gen
            selected_mode = ResolutionMode(str(mode_select.value))
            state["mode"] = selected_mode
            explicit = str(path_input.value or "").strip() or None

            notif = ui.notification("Validating PFETL Core executable…", spinner=True, timeout=None)
            try:
                chosen, resolve_err = await run.io_bound(
                    _resolve_single_candidate,
                    selected_mode,
                    explicit,
                )
                if int(str(state["probe_gen"])) != gen:
                    return
                if chosen is None:
                    state["candidate"] = None
                    state["capability"] = None
                    error_label.set_text(resolve_err)
                    error_label.classes(remove="hidden")
                    _render_status()
                    return
                capability = await run.io_bound(probe_command_capabilities, chosen)
                if int(str(state["probe_gen"])) != gen:
                    return
                state["candidate"] = chosen
                state["capability"] = capability
                path_input.set_value(chosen.executable_path)
                if capability.status != CapabilityStatus.SUPPORTED:
                    error_label.set_text(capability.reason or "Executable is not supported.")
                    error_label.classes(remove="hidden")
                _render_status()
            finally:
                notif.dismiss()

        def _save_selection() -> None:
            if coordinator is not None and coordinator.is_busy:
                ui.notify(
                    "Core preferences cannot be modified during a pipeline refresh.",
                    type="warning",
                )
                return
            raw_cmd = state.get("candidate")
            raw_cap = state.get("capability")
            if not isinstance(raw_cmd, CoreCommand) or not isinstance(raw_cap, CoreCapability):
                return
            if raw_cap.status != CapabilityStatus.SUPPORTED or not raw_cap.can_run:
                return
            selection = CoreSelection(
                mode=ResolutionMode(str(mode_select.value)),
                command=raw_cmd,
                capability=raw_cap,
                confirmed_at=datetime.now(UTC),
            )
            pref_repo.save_confirmed_selection(selection)
            ui.notify(
                f"Saved PFETL Core {raw_cap.version.format() if raw_cap.version else ''}.",
                type="positive",
            )
            dialog.close()
            if on_saved is not None:
                on_saved()

        with ui.row().classes("w-full items-center gap-2"):
            ui.button("Discover & Validate", icon="search", on_click=_run_probe).props(
                "outline dense no-caps color=primary"
            )

        _render_status()

        @ui.refreshable
        def _history_section() -> None:
            _render_history_entries(
                pref_repo,
                mode_select=mode_select,
                path_input=path_input,
                on_changed=lambda: _history_section.refresh(),
            )

        _history_section()

        def _reset_all() -> None:
            if coordinator is not None and coordinator.is_busy:
                ui.notify(
                    "Core preferences cannot be reset during a pipeline refresh.",
                    type="warning",
                )
                return
            pref_repo.reset()
            state["candidate"] = None
            state["capability"] = None
            path_input.set_value("")
            error_label.classes(add="hidden")
            _render_status()
            _history_section.refresh()
            if on_saved is not None:
                on_saved()

        save_btn.on_click(_save_selection)
        with (
            ui.row()
            .classes("w-full items-center justify-between pt-2 border-t")
            .style(f"border-color: {StudioColor.BORDER}")
        ):
            ui.button("Reset Setup", on_click=_reset_all).props("flat no-caps color=negative")
            with ui.row().classes("items-center gap-2") as footer_actions:
                ui.button("Cancel", on_click=dialog.close).props("flat no-caps color=grey-5")
                save_btn.move(footer_actions)

    dialog.open()


def render_core_header_controls(
    coordinator: CoreRefreshCoordinator,
    pref_repo: CorePreferenceRepository,
    profile: PFETLProfile | None,
    *,
    active_path: str,
    published_core_version: str | None = None,
    latest_run_summary: str | None = None,
) -> None:
    """Render compact Pipeline Console, Open/Switch Core, and Core Setup header controls."""
    is_pinned = coordinator.is_parent_pinned
    saved_selection = None if is_pinned else pref_repo.load().active_selection
    selection = coordinator.resolve_effective_selection(saved_selection)

    if is_pinned and selection is None and not coordinator.parent_validation_error:
        selection = coordinator.ensure_parent_selection_validated()

    if is_pinned:
        setup_tooltip = (
            f"Hosted by PFETL Core {selection.capability.version.format()} (locked)"
            if selection and selection.capability.version
            else "Hosted by PFETL Core (locked to launching host)"
        )
    else:
        setup_tooltip = (
            f"Core executable setup ({selection.capability.version.format()})"
            if selection and selection.capability.version
            else "Configure PFETL Core executable"
        )

    setup_btn = ui.button(
        icon="verified_user" if is_pinned else "tune",
        on_click=lambda: open_core_setup_dialog(
            pref_repo,
            coordinator=coordinator,
            published_core_version=published_core_version,
            on_saved=lambda: ui.navigate.to(active_path),
        ),
    ).props("flat round dense color=white")
    with setup_btn:
        ui.tooltip(setup_tooltip)

    if coordinator.can_focus_parent_window:

        def _on_switch_core() -> None:
            result = coordinator.focus_parent_core()
            ui.notify(result.message, type="positive" if result.accepted else "warning")

        switch_btn = ui.button(
            "Switch to Core",
            icon="open_in_new",
            on_click=_on_switch_core,
        ).props("outline dense size=sm no-caps color=grey-3")
        with switch_btn:
            ui.tooltip("Bring the running PFETL Core window to the foreground")
    else:
        open_reason = coordinator.get_open_core_disabled_reason(profile, selection)

        def _on_open_core() -> None:
            result = coordinator.open_core_desktop(profile, selection)
            ui.notify(
                result.message,
                type="positive" if result.accepted else "warning",
            )

        open_btn = ui.button(
            "Open Core",
            icon="open_in_new",
            on_click=_on_open_core,
        ).props("outline dense size=sm no-caps color=grey-3")
        if open_reason is not None:
            open_btn.disable()
        with open_btn:
            ui.tooltip(open_reason or "Open PFETL Core desktop with the active profile")

    console_btn = ui.button(
        "Run Pipeline",
        icon="play_arrow",
        on_click=lambda: open_pipeline_console_dialog(
            coordinator,
            pref_repo,
            profile,
            active_path=active_path,
            published_core_version=published_core_version,
            latest_run_summary=latest_run_summary,
        ),
    ).props("dense size=sm no-caps color=primary")
    with console_btn:
        ui.tooltip("Open Pipeline Diagnostics & Execution Console")


def render_refresh_busy_shell(
    coordinator: CoreRefreshCoordinator,
    *,
    active_path: str,
    profile: PFETLProfile | None = None,
) -> None:
    """Render a clean progress-only shell with active phase progress and full live log."""
    snap = coordinator.snapshot()
    last_cursor: dict[str, int] = {"value": -1}

    with ui.column().classes("w-full max-w-[1080px] mx-auto px-6 py-8 gap-4"):
        with ui.card().classes("studio-card w-full p-6 rounded-xl gap-4"):
            with ui.row().classes("w-full items-center justify-between gap-3 flex-wrap"):
                with ui.row().classes("items-center gap-3"):
                    ui.spinner(size="md", color="primary")
                    with ui.column().classes("gap-0"):
                        ui.label("Pipeline Refresh in Progress").classes("text-lg font-semibold")
                        ui.label(
                            f"Profile: {snap.profile_label or 'Active profile'} — "
                            "Studio views are paused until the new publication is verified."
                        ).classes("text-xs").style(f"color: {StudioColor.MUTED}")
                with ui.row().classes("items-center gap-3"):
                    state_badge_slot = ui.row().classes("items-center")
                    elapsed_label = ui.label(_format_elapsed(snap.elapsed_seconds)).classes(
                        "text-base font-mono font-bold tabular-nums"
                    )

            with (
                ui.column()
                .classes("w-full p-4 rounded-xl border gap-2")
                .style(
                    f"background-color: {StudioColor.SIDEBAR}; border-color: {StudioColor.BORDER}"
                )
            ):
                with ui.row().classes("w-full items-center justify-between gap-2 flex-wrap"):
                    phase_label = ui.label(snap.current_phase or snap.stage_label).classes(
                        "text-sm font-semibold"
                    )
                    pct_label = (
                        ui.label("Starting…")
                        .classes("text-xs font-mono tabular-nums")
                        .style(f"color: {StudioColor.ACCENT}")
                    )
                phase_bar = ui.linear_progress(value=0.0, show_value=False).props(
                    "rounded size=10px color=primary track-color=grey-9 indeterminate"
                )

            log_html = (
                ui.html("", sanitize=False)
                .classes(
                    "w-full max-h-[520px] overflow-y-auto p-4 rounded-lg border "
                    "font-mono text-xs leading-relaxed"
                )
                .style(
                    f"background-color: {StudioColor.SIDEBAR}; border-color: {StudioColor.BORDER};"
                )
            )

            with (
                ui.row()
                .classes("w-full items-center justify-between gap-2 flex-wrap pt-2 border-t")
                .style(f"border-color: {StudioColor.BORDER}")
            ):
                with ui.row().classes("items-center gap-2 flex-wrap"):
                    _render_folder_buttons(profile)
                ui.label("Logs stream live from PFETL Core.").classes("text-[11px]").style(
                    f"color: {StudioColor.DIM}"
                )

            def _poll() -> None:
                current: CoordinatorSnapshot = coordinator.snapshot()
                elapsed_label.set_text(_format_elapsed(current.elapsed_seconds))
                state_badge_slot.clear()
                with state_badge_slot:
                    status_badge(current.state.value.replace("_", " ").upper(), tone=BadgeTone.INFO)

                phase_title = current.current_phase or current.stage_label
                phase_label.set_text(phase_title)
                if current.current_phase_pct is not None:
                    pct_val = max(0.0, min(100.0, current.current_phase_pct))
                    pct_label.set_text(f"{pct_val:.0f}%")
                    phase_bar.props(remove="indeterminate")
                    phase_bar.set_value(pct_val / 100.0)
                else:
                    pct_label.set_text("In progress…")
                    phase_bar.props("indeterminate")

                if current.log_cursor != last_cursor["value"]:
                    last_cursor["value"] = current.log_cursor
                    log_html.set_content(_format_log_html(current.structured_logs, "all"))

                if not current.is_busy:
                    timer.cancel()
                    ui.navigate.to(active_path)

            timer = ui.timer(0.35, _poll)
            _poll()


def render_refresh_outcome_banner(
    coordinator: CoreRefreshCoordinator,
    *,
    active_path: str,
) -> None:
    """Render concise terminal refresh outcome banner with Operations link."""
    snap = coordinator.snapshot()
    if snap.is_busy or not snap.is_terminal or snap.outcome_dismissed:
        return

    tone = BadgeTone.SUCCESS
    if snap.outcome == TerminalOutcome.COMMITTED_WITH_WARNING:
        tone = BadgeTone.WARNING
    elif snap.state in {CoordinatorState.FAILED, CoordinatorState.RECOVERY_REQUIRED}:
        tone = BadgeTone.ERROR

    border_color = {
        BadgeTone.SUCCESS: StudioColor.SUCCESS,
        BadgeTone.WARNING: StudioColor.WARNING,
        BadgeTone.ERROR: StudioColor.ERROR,
    }.get(tone, StudioColor.BORDER)

    with (
        ui.card()
        .classes("studio-card w-full p-4 rounded-xl gap-2 border")
        .style(f"border-color: {border_color};")
    ):
        with ui.row().classes("w-full items-start justify-between gap-3"):
            with ui.column().classes("gap-1 flex-1 min-w-0"):
                with ui.row().classes("items-center gap-2 flex-wrap"):
                    status_badge(
                        snap.outcome.value.replace("_", " ").upper()
                        if snap.outcome
                        else snap.state.value.upper(),
                        tone=tone,
                    )
                    ui.label(snap.headline).classes("text-sm font-semibold")
                if snap.detail:
                    ui.label(snap.detail).classes("text-xs").style(f"color: {StudioColor.MUTED}")
                if snap.warning_note:
                    ui.label(snap.warning_note).classes("text-xs").style(
                        f"color: {StudioColor.WARNING}"
                    )
                if snap.remediation:
                    ui.label(snap.remediation).classes("text-xs").style(f"color: {StudioColor.DIM}")

            with ui.row().classes("items-center gap-2 shrink-0"):
                ui.button(
                    "Open Operations",
                    icon="engineering",
                    on_click=lambda: ui.navigate.to("/operations"),
                ).props("outline dense size=sm no-caps color=primary")

                def _dismiss() -> None:
                    coordinator.dismiss_outcome()
                    ui.navigate.to(active_path)

                ui.button(icon="close", on_click=_dismiss).props(
                    "flat round dense size=sm color=grey-4"
                )
