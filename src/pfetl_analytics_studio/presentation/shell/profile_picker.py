"""Profile picker, TOML browser, and recent-profile UI components."""

from __future__ import annotations

import os
import string
import subprocess
import sys
from collections.abc import Awaitable, Callable
from pathlib import Path

from nicegui import run, ui

from pfetl_analytics_studio.application import (
    AppContext,
    AppSessionManager,
    delete_recent_profile,
    load_recent_profiles,
    open_and_persist_profile,
    rename_recent_profile,
    strip_quotes,
    toggle_profile_pin,
)
from pfetl_analytics_studio.state import RecentProfileRecord
from pfetl_analytics_studio.ui import BadgeTone, StudioColor, status_badge


def list_toml_picker_entries(directory: Path) -> tuple[Path, list[Path], list[Path]]:
    """List sorted subdirectories and ``.toml`` files under ``directory`` safely.

    Parameters
    ----------
    directory : Path
        Target directory to inspect; falls back to ``Path.cwd()`` if unavailable.

    Returns
    -------
    tuple[Path, list[Path], list[Path]]
        Resolved ``(current_dir, subdirectories, toml_files)``.
    """
    target = directory if directory.exists() and directory.is_dir() else Path.cwd()
    try:
        resolved = target.resolve()
        children = list(resolved.iterdir())
    except OSError:
        resolved = Path.cwd().resolve()
        try:
            children = list(resolved.iterdir())
        except OSError:
            return resolved, [], []

    dirs = sorted(
        (p for p in children if p.is_dir() and not p.name.startswith(".")),
        key=lambda p: p.name.lower(),
    )
    toml_files = sorted(
        (p for p in children if p.is_file() and p.suffix.lower() == ".toml"),
        key=lambda p: p.name.lower(),
    )
    return resolved, dirs, toml_files


def pick_native_toml_file(title: str, initial_path: str = "") -> tuple[str | None, bool]:
    """Open the native OS file-chooser dialog filtering ``.toml`` files cleanly.

    Executes inside a short-lived Python subprocess so Tcl/Tk main-thread affinity stays
    isolated from the NiceGUI web server event loop and forces the dialog to foreground.

    Parameters
    ----------
    title : str
        Window title displayed in the OS file chooser.
    initial_path : str, optional
        Existing file or directory path used as the initial directory.

    Returns
    -------
    tuple[str | None, bool]
        ``(selected_path_or_None, native_dialog_supported)``. When ``native_dialog_supported``
        is False, callers may fall back cleanly to the in-app directory browser.
    """
    cleaned = strip_quotes(initial_path)
    start_dir = Path.cwd()
    if cleaned:
        candidate = Path(cleaned)
        if candidate.is_dir():
            start_dir = candidate
        elif candidate.parent.exists() and candidate.parent.is_dir():
            start_dir = candidate.parent
    if not start_dir.exists() or not start_dir.is_dir():
        start_dir = Path.cwd()

    script = (
        "import sys, tkinter as tk; from tkinter import filedialog; "
        "r = tk.Tk(); r.withdraw(); r.attributes('-topmost', True); r.update(); "
        "p = filedialog.askopenfilename("
        "parent=r, title=sys.argv[1], initialdir=sys.argv[2], "
        "filetypes=[('TOML files', '*.toml'), ('All files', '*.*')]); "
        "r.destroy(); print(p or '')"
    )
    try:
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


def list_available_picker_roots() -> list[Path]:
    """Return accessible filesystem roots and common user starting directories."""
    roots: list[Path] = [Path.cwd().resolve(), Path.home().resolve()]
    if os.name == "nt":
        for letter in string.ascii_uppercase:
            drive = Path(f"{letter}:\\")
            if drive.exists():
                roots.append(drive)
    else:
        roots.append(Path("/"))

    deduped: list[Path] = []
    seen: set[Path] = set()
    for root in roots:
        if root not in seen:
            seen.add(root)
            deduped.append(root)
    return deduped


def open_toml_browser_dialog(
    title: str,
    initial_path_str: str,
    on_select: Callable[[Path], object],
) -> None:
    """Open an in-app browser modal for selecting a local ``.toml`` file."""
    cleaned = strip_quotes(initial_path_str)
    start_candidate = Path(cleaned).parent if cleaned else Path.cwd()
    state: dict[str, Path] = {"dir": start_candidate}

    dialog = ui.dialog()
    with dialog, ui.card().classes("studio-card w-[640px] max-w-full p-5 rounded-lg gap-3"):
        with ui.row().classes("w-full items-center justify-between"):
            ui.label(title).classes("text-base font-semibold")
            ui.button(icon="close", on_click=dialog.close).props("flat round dense color=white")

        path_banner = (
            ui.label("").classes("text-xs font-mono break-all").style(f"color: {StudioColor.MUTED}")
        )
        list_container = (
            ui.column()
            .classes("w-full max-h-[340px] overflow-y-auto gap-1 p-2 rounded border")
            .style(f"background-color: {StudioColor.SIDEBAR}; border-color: {StudioColor.BORDER}")
        )

        def _make_dir_cb(target: Path) -> Callable[[], None]:
            def _open_dir() -> None:
                _render_dir(target)

            return _open_dir

        def _make_file_cb(chosen: Path) -> Callable[[], None]:
            def _pick() -> None:
                on_select(chosen)
                dialog.close()

            return _pick

        def _render_dir(target_dir: Path) -> None:
            resolved, dirs, tomls = list_toml_picker_entries(target_dir)
            state["dir"] = resolved
            path_banner.set_text(str(resolved))
            list_container.clear()
            with list_container:
                if resolved.parent != resolved:
                    with (
                        ui.row()
                        .classes("w-full items-center gap-2 px-2 py-1 rounded cursor-pointer")
                        .on("click", _make_dir_cb(resolved.parent))
                    ):
                        ui.icon("arrow_upward", size="xs").style(f"color: {StudioColor.MUTED}")
                        ui.label(".. (Parent Directory)").classes("text-xs font-mono")

                for sub in dirs:
                    with (
                        ui.row()
                        .classes("w-full items-center gap-2 px-2 py-1 rounded cursor-pointer")
                        .on("click", _make_dir_cb(sub))
                    ):
                        ui.icon("folder", size="xs").style(f"color: {StudioColor.WARNING}")
                        ui.label(sub.name).classes("text-xs font-mono")

                for toml in tomls:
                    with (
                        ui.row()
                        .classes("w-full items-center gap-2 px-2 py-1 rounded cursor-pointer")
                        .style(f"background-color: {StudioColor.SURFACE_ALT}")
                        .on("click", _make_file_cb(toml))
                    ):
                        ui.icon("description", size="xs").style(f"color: {StudioColor.ACCENT}")
                        ui.label(toml.name).classes("text-xs font-mono font-semibold")

                if not dirs and not tomls:
                    ui.label("No subdirectories or .toml files found here.").classes(
                        "text-xs italic p-2"
                    ).style(f"color: {StudioColor.MUTED}")

        with ui.row().classes("w-full items-center gap-1 flex-wrap"):
            for root in list_available_picker_roots():
                ui.button(str(root), on_click=_make_dir_cb(root)).props("outline dense size=xs")

        _render_dir(start_candidate)

    dialog.open()


def render_profile_picker_form(
    session: AppSessionManager,
    ctx: AppContext,
    *,
    redirect_path: str = "/overview",
    parent_dialog: ui.dialog | None = None,
) -> None:
    """Render cleanly aligned Settings + FinancialRules inputs with native OS file chooser."""
    default_settings = str(ctx.profile.settings_path) if ctx.profile else ""
    default_rules = str(ctx.profile.rules_path) if ctx.profile else ""
    default_label = ctx.profile.label if ctx.profile else ""

    with ui.column().classes("w-full gap-4"):

        def _render_toml_field(
            field_label: str,
            picker_title: str,
            initial_value: str,
            placeholder: str,
            fallback_hint: Callable[[], str] | None = None,
        ) -> ui.input:
            with ui.column().classes("w-full gap-1"):
                ui.label(field_label).classes("text-xs font-semibold").style(
                    f"color: {StudioColor.MUTED}"
                )
                with ui.row().classes("w-full items-center gap-2 no-wrap"):
                    field_input = (
                        ui.input(value=initial_value, placeholder=placeholder)
                        .props("dense outlined dark hide-bottom-space")
                        .classes("flex-1 font-mono text-xs")
                    )

                    async def _browse() -> None:
                        hint = str(field_input.value or (fallback_hint() if fallback_hint else ""))
                        picked, supported = await run.io_bound(
                            pick_native_toml_file,
                            picker_title,
                            hint,
                        )
                        if picked:
                            field_input.set_value(picked)
                        elif not supported:
                            open_toml_browser_dialog(
                                picker_title,
                                hint,
                                lambda chosen: field_input.set_value(str(chosen)),
                            )

                    ui.button("Browse...", icon="launch", on_click=_browse).props(
                        "outline no-caps color=primary"
                    ).classes("h-[40px] shrink-0 px-3 text-xs")
            return field_input

        settings_input = _render_toml_field(
            field_label="Settings TOML",
            picker_title="Select PFETL Settings TOML",
            initial_value=default_settings,
            placeholder=r"Select or paste Settings TOML path (e.g. G:\...\settings.toml)",
        )
        rules_input = _render_toml_field(
            field_label="FinancialRules TOML",
            picker_title="Select PFETL FinancialRules TOML",
            initial_value=default_rules,
            placeholder=r"Select or paste FinancialRules TOML path (e.g. G:\...\financial_rules.toml)",
            fallback_hint=lambda: str(settings_input.value or ""),
        )

        with ui.column().classes("w-full gap-1"):
            ui.label("Profile Label (Optional)").classes("text-xs font-semibold").style(
                f"color: {StudioColor.MUTED}"
            )
            label_input = (
                ui.input(
                    value=default_label,
                    placeholder="Optional display name (defaults to settings filename)",
                )
                .props("dense outlined dark hide-bottom-space")
                .classes("w-full text-xs")
            )
            pin_switch = ui.checkbox("Save & Pin to Profile Library", value=True).props(
                "dense dark"
            )

        error_box = (
            ui.label("")
            .classes("w-full text-xs p-3 rounded hidden")
            .style(
                f"background-color: #1F1215; border: 1px solid {StudioColor.ERROR}; "
                f"color: {StudioColor.TEXT}"
            )
        )

        async def _submit() -> None:
            notif = ui.notification(
                "Loading PFETL profile & hydrating warehouse…",
                spinner=True,
                timeout=None,
            )
            try:
                res = await run.io_bound(
                    open_and_persist_profile,
                    session,
                    settings_path=str(settings_input.value or ""),
                    rules_path=str(rules_input.value or ""),
                    label=str(label_input.value or ""),
                    is_pinned=bool(pin_switch.value),
                )
            finally:
                notif.dismiss()
            if not res.is_ok or res.profile is None:
                msg = res.error.message if res.error else "Unable to load profile pair."
                error_box.set_text(msg)
                error_box.classes(remove="hidden")
                return

            if parent_dialog is not None:
                parent_dialog.close()
            ui.navigate.to(redirect_path)

        with (
            ui.row()
            .classes("w-full items-center justify-between pt-2 border-t")
            .style(f"border-color: {StudioColor.BORDER}")
        ):
            ui.label("Reads both TOMLs read-only; never modifies Core configuration.").classes(
                "text-xs"
            ).style(f"color: {StudioColor.DIM}")
            with ui.row().classes("items-center gap-2"):
                if parent_dialog is not None:
                    ui.button("Cancel", on_click=parent_dialog.close).props(
                        "flat no-caps color=grey-5"
                    )
                ui.button("Open Workspace", icon="check", on_click=_submit).props(
                    "no-caps color=primary"
                ).classes("px-4 h-[38px] font-semibold")


def open_profile_picker_dialog(
    session: AppSessionManager,
    ctx: AppContext,
    active_path: str,
) -> None:
    """Open modal dialog for choosing or switching Settings + FinancialRules TOMLs."""
    dialog = ui.dialog()
    with dialog, ui.card().classes("studio-card w-[620px] max-w-full p-6 rounded-lg gap-3"):
        with ui.row().classes("w-full items-center justify-between"):
            ui.label("Open PFETL Profile Pair").classes("text-lg font-semibold")
            ui.button(icon="close", on_click=dialog.close).props("flat round dense color=white")
        ui.label(
            "Select the exact Settings TOML and FinancialRules TOML files used by PFETL Core. "
            "Studio reads both files strictly read-only."
        ).classes("text-xs").style(f"color: {StudioColor.MUTED}")
        render_profile_picker_form(
            session,
            ctx,
            redirect_path=active_path,
            parent_dialog=dialog,
        )
    dialog.open()


def render_recent_profiles_card(
    session: AppSessionManager,
    redirect_path: str = "/overview",
) -> None:
    """Render saved/pinned PFETL profiles with Pin, Rename, Remove, and one-click Open."""

    @ui.refreshable
    def _profiles_list() -> None:
        recent = load_recent_profiles()
        with ui.card().classes("studio-card w-full p-5 rounded-xl h-full gap-2"):
            with ui.row().classes("w-full items-center justify-between"):
                ui.label("Saved & Recent PFETL Profiles").classes("text-base font-semibold")
                status_badge(f"{len(recent)} saved", tone=BadgeTone.INFO, outline=True)
            if not recent:
                ui.label(
                    "No saved profiles yet. Connect a TOML pair on the left to save one."
                ).classes("text-xs italic mt-2").style(f"color: {StudioColor.MUTED}")
                return

            with (
                ui.column()
                .classes("w-full divide-y mt-1")
                .style(f"border-color: {StudioColor.BORDER}")
            ):
                for item in recent:

                    def _make_switch(rec: RecentProfileRecord) -> Callable[[], Awaitable[None]]:
                        async def _do_switch() -> None:
                            notif = ui.notification(
                                f"Loading profile '{rec.label}' & hydrating warehouse…",
                                spinner=True,
                                timeout=None,
                            )
                            try:
                                await run.io_bound(
                                    open_and_persist_profile,
                                    session,
                                    settings_path=str(rec.settings_path),
                                    rules_path=str(rec.rules_path),
                                    label=rec.label,
                                )
                            finally:
                                notif.dismiss()
                            ui.navigate.to(redirect_path)

                        return _do_switch

                    def _make_pin(rec: RecentProfileRecord) -> Callable[[], None]:
                        def _do_pin() -> None:
                            toggle_profile_pin(rec.profile_id, pinned=not rec.is_pinned)
                            _profiles_list.refresh()

                        return _do_pin

                    def _make_remove(rec: RecentProfileRecord) -> Callable[[], None]:
                        def _do_remove() -> None:
                            delete_recent_profile(rec.profile_id)
                            _profiles_list.refresh()

                        return _do_remove

                    def _make_rename(rec: RecentProfileRecord) -> Callable[[], None]:
                        def _do_rename() -> None:
                            dlg = ui.dialog()
                            with dlg, ui.card().classes("studio-card w-80 p-4 gap-3"):
                                ui.label("Rename Profile").classes("text-sm font-semibold")
                                name_in = ui.input(value=rec.label, label="Profile Name").props(
                                    "dense outlined dark"
                                )

                                def _save_name() -> None:
                                    val = str(name_in.value or "").strip()
                                    if val:
                                        rename_recent_profile(rec.profile_id, val)
                                        dlg.close()
                                        _profiles_list.refresh()

                                with ui.row().classes("w-full justify-end gap-2"):
                                    ui.button("Cancel", on_click=dlg.close).props("flat dense")
                                    ui.button("Save", on_click=_save_name).props(
                                        "dense color=primary"
                                    )
                            dlg.open()

                        return _do_rename

                    files_ok = item.settings_path.exists() and item.rules_path.exists()
                    with ui.row().classes("w-full items-center justify-between py-2 gap-2"):
                        with ui.column().classes("gap-0 min-w-0 flex-1"):
                            with ui.row().classes("items-center gap-1.5"):
                                if item.is_pinned:
                                    ui.icon("push_pin", size="14px").style(
                                        f"color: {StudioColor.ACCENT}"
                                    )
                                ui.label(item.label).classes("text-sm font-medium truncate")
                            ui.label(f"{item.settings_path.name} | {item.rules_path.name}").classes(
                                "text-xs font-mono truncate"
                            ).style(f"color: {StudioColor.MUTED}")
                        with ui.row().classes("items-center gap-1 shrink-0"):
                            status_badge(
                                "Ready" if files_ok else "Missing",
                                tone=BadgeTone.SUCCESS if files_ok else BadgeTone.ERROR,
                                outline=True,
                            )
                            ui.button(
                                icon="push_pin",
                                on_click=_make_pin(item),
                            ).props(
                                f"flat round dense size=xs color={'primary' if item.is_pinned else 'grey-5'}"
                            )
                            ui.button(icon="edit", on_click=_make_rename(item)).props(
                                "flat round dense size=xs color=grey-5"
                            )
                            ui.button(icon="delete_outline", on_click=_make_remove(item)).props(
                                "flat round dense size=xs color=negative"
                            )
                            ui.button("Open", on_click=_make_switch(item)).props(
                                "outline dense size=sm no-caps color=primary"
                            )

    _profiles_list()


def render_overview_context_cards(session: AppSessionManager, ctx: AppContext) -> None:
    """Render onboarding profile picker & recent profiles when no profile is active."""
    if ctx.profile is not None:
        return

    with ui.grid(columns=1).classes("lg:grid-cols-12 w-full gap-4 items-stretch"):
        with ui.card().classes("studio-card w-full p-5 rounded-xl gap-4 h-full lg:col-span-7"):
            with ui.row().classes("items-center gap-3"):
                with (
                    ui.element("div")
                    .classes("w-9 h-9 rounded-lg flex items-center justify-center shrink-0")
                    .style(
                        f"background-color: {StudioColor.SURFACE_ALT}; "
                        f"border: 1px solid {StudioColor.BORDER};"
                    )
                ):
                    ui.icon("folder_open", size="20px").style(f"color: {StudioColor.ACCENT}")
                with ui.column().classes("gap-0"):
                    ui.label("Connect PFETL Profile").classes("text-base font-semibold")
                    ui.label(
                        "Select Settings TOML and FinancialRules TOML files to inspect."
                    ).classes("text-xs").style(f"color: {StudioColor.MUTED}")
            render_profile_picker_form(session, ctx, redirect_path="/overview")
        with ui.column().classes("w-full h-full lg:col-span-5"):
            render_recent_profiles_card(session)


__all__ = [
    "list_available_picker_roots",
    "list_toml_picker_entries",
    "open_profile_picker_dialog",
    "open_toml_browser_dialog",
    "pick_native_toml_file",
    "render_overview_context_cards",
    "render_profile_picker_form",
    "render_recent_profiles_card",
]
