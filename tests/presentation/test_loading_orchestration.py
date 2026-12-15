"""Tests for async loading states, stale-response protection, lazy tabs, and error isolation."""

from __future__ import annotations

import asyncio

from nicegui import Client
from nicegui.page import page

from pfetl_analytics_studio.application import AppContext, ContextIdentity, PerformanceRecorder
from pfetl_analytics_studio.presentation.components import (
    AsyncSectionStatus,
    LazyTabController,
    LoadingPhase,
    SectionLoadOptions,
    SectionTask,
    run_async_section,
    run_progressive_sections,
)


def test_lazy_tab_controller_defers_inactive_tabs_and_reuses_loaded_state() -> None:
    """Verify inactive tabs never execute queries until activated and reuse state per context."""
    controller = LazyTabController()
    executed: list[str] = []

    controller.register("overview", lambda: executed.append("overview"))
    controller.register("lots", lambda: executed.append("lots"))
    controller.register("evidence", lambda: executed.append("evidence"))

    assert executed == []
    assert not controller.is_loaded("lots")

    id_1 = ContextIdentity.from_context(AppContext(analytical_run_id="run_1", refresh_token=1))
    id_2 = ContextIdentity.from_context(AppContext(analytical_run_id="run_1", refresh_token=2))

    assert controller.activate("overview", identity=id_1)
    assert executed == ["overview"]
    assert "lots" not in controller.loaded_tabs()

    # Repeated activation with same context does not re-query.
    assert not controller.activate("overview", identity=id_1)
    assert executed == ["overview"]

    # Activating a previously inactive tab executes its query once.
    assert controller.activate("lots", identity=id_1)
    assert executed == ["overview", "lots"]

    # Context transition triggers reload on next activation.
    assert controller.activate("lots", identity=id_2)
    assert executed == ["overview", "lots", "lots"]

    controller.invalidate("lots")
    assert not controller.is_loaded("lots")


def test_async_section_stale_suppression_and_progressive_error_isolation() -> None:
    """Verify stale async results are discarded and secondary section failures are isolated."""
    rendered: list[str] = []
    recorder = PerformanceRecorder()

    with Client(page("/_test_loading_orchestration")) as client:
        with client.layout:
            from nicegui import ui

            primary_box = ui.column()
            secondary_box = ui.column()
            stale_box = ui.column()

        ctx_state = {
            "identity": ContextIdentity.from_context(
                AppContext(analytical_run_id="run_1", refresh_token=1)
            )
        }
        new_identity = ContextIdentity.from_context(
            AppContext(analytical_run_id="run_2", refresh_token=2)
        )

        def _mutating_loader() -> str:
            # Context transitions mid-flight before loader completes.
            ctx_state["identity"] = new_identity
            return "stale_payload"

        async def _scenario() -> tuple[AsyncSectionStatus, dict[str, AsyncSectionStatus]]:
            stale_status = await run_async_section(
                stale_box,
                _mutating_loader,
                lambda val: rendered.append(val),
                options=SectionLoadOptions(
                    loading_phase=LoadingPhase.STALE_REFRESH,
                    expected_identity=ContextIdentity.from_context(
                        AppContext(analytical_run_id="run_1", refresh_token=1)
                    ),
                    context_identity_provider=lambda: ctx_state["identity"],
                    recorder=recorder,
                    operation_name="stale_section",
                ),
            )

            progressive_statuses = await run_progressive_sections(
                [
                    SectionTask(
                        section_id="primary",
                        container=primary_box,
                        loader=lambda: "headline_ok",
                        render_ready=lambda val: rendered.append(val),
                        is_primary=True,
                        options=SectionLoadOptions(
                            loading_phase=LoadingPhase.INITIAL_LOADING,
                            expected_identity=new_identity,
                            context_identity_provider=lambda: ctx_state["identity"],
                            recorder=recorder,
                            operation_name="primary_section",
                        ),
                    ),
                    SectionTask(
                        section_id="secondary_diag",
                        container=secondary_box,
                        loader=lambda: (_ for _ in ()).throw(RuntimeError("diag failed")),
                        render_ready=lambda val: rendered.append(str(val)),
                        is_primary=False,
                        options=SectionLoadOptions(
                            loading_phase=LoadingPhase.DEFERRED_LOADING,
                            error_title="Secondary Diagnostics Unavailable",
                        ),
                    ),
                ]
            )
            return stale_status, progressive_statuses

        stale_result, progressive_result = asyncio.run(_scenario())

    assert stale_result == AsyncSectionStatus.STALE_IGNORED
    assert "stale_payload" not in rendered
    assert progressive_result["primary"] == AsyncSectionStatus.READY
    assert progressive_result["secondary_diag"] == AsyncSectionStatus.FAILED
    assert "headline_ok" in rendered
    assert recorder.summary().total_operations == 1
