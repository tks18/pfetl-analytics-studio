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
    CoreCapability,
    CoreCommand,
    CorePreferenceRepository,
    CoreRefreshCoordinator,
    CoreSelection,
    LaunchKind,
    ResolutionMode,
    TerminalOutcome,
    build_subprocess_creation_flags,
    probe_command_capabilities,
    resolve_core_candidates,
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
                    placeholder="Path to unified PFETL.exe, pfetl CLI, or Python environment",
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
                candidates = await run.io_bound(
                    resolve_core_candidates,
                    selected_mode,
                    explicit_path=explicit,
                )
                if int(str(state["probe_gen"])) != gen:
                    return
                if not candidates:
                    state["candidate"] = None
                    state["capability"] = None
                    error_label.set_text(
                        f"No executable found for mode '{_MODE_LABELS[selected_mode]}'."
                    )
                    error_label.classes(remove="hidden")
                    _render_status()
                    return
                chosen = candidates[0]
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
) -> None:
    """Render compact Run Pipeline, Open/Switch Core, and Core Setup controls in the header."""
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

    run_reason = coordinator.get_run_disabled_reason(profile, selection)

    def _on_run_pipeline() -> None:
        result = coordinator.start_refresh(profile, selection)
        if not result.accepted:
            ui.notify(result.message, type="warning")
            return
        ui.navigate.to(active_path)

    run_btn = ui.button(
        "Run Pipeline",
        icon="play_arrow",
        on_click=_on_run_pipeline,
    ).props("dense size=sm no-caps color=primary")
    if run_reason is not None:
        run_btn.disable()
    with run_btn:
        ui.tooltip(run_reason or "Run PFETL Core unattended on the active profile")


def render_refresh_busy_shell(
    coordinator: CoreRefreshCoordinator,
    *,
    active_path: str,
) -> None:
    """Render a blocking progress-only shell displaying live sanitized Core output."""
    snap = coordinator.snapshot()
    with ui.column().classes("w-full max-w-[920px] mx-auto px-6 py-10 gap-5"):
        with ui.card().classes("studio-card w-full p-6 rounded-xl gap-4"):
            with ui.row().classes("w-full items-center justify-between gap-3 flex-wrap"):
                with ui.row().classes("items-center gap-3"):
                    ui.spinner(size="md", color="primary")
                    with ui.column().classes("gap-0"):
                        ui.label("Pipeline Refresh in Progress").classes("text-lg font-semibold")
                        ui.label(
                            f"Profile: {snap.profile_label or 'Active profile'} — "
                            "Studio views are temporarily paused until verification completes."
                        ).classes("text-xs").style(f"color: {StudioColor.MUTED}")
                elapsed_label = ui.label(_format_elapsed(snap.elapsed_seconds)).classes(
                    "text-sm font-mono tabular-nums"
                )

            stage_label = ui.label(snap.stage_label).classes("text-sm font-medium")
            log_html = (
                ui.html("", sanitize=False)
                .classes(
                    "w-full max-h-[380px] overflow-y-auto p-3 rounded-lg border font-mono text-xs"
                )
                .style(
                    f"background-color: {StudioColor.SIDEBAR}; "
                    f"border-color: {StudioColor.BORDER}; "
                    "white-space: pre-wrap; word-break: break-word;"
                )
            )

            last_cursor: dict[str, int] = {"value": -1}

            def _poll() -> None:
                current: CoordinatorSnapshot = coordinator.snapshot()
                elapsed_label.set_text(_format_elapsed(current.elapsed_seconds))
                stage_label.set_text(current.stage_label)
                if current.log_cursor != last_cursor["value"]:
                    last_cursor["value"] = current.log_cursor
                    escaped = (
                        "\n".join(html.escape(line) for line in current.log_lines)
                        or "Waiting for PFETL Core output…"
                    )
                    log_html.set_content(escaped)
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
