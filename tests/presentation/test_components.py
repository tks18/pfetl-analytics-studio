"""Unit tests for reusable ``presentation.components`` primitives."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from nicegui import Client, ui
from nicegui.page import page

from pfetl_analytics_studio.presentation.components import (
    AsyncSectionStatus,
    BadgeTone,
    EmptyStateReason,
    PageStateKind,
    SectionMeta,
    TableColumnSpec,
    TableConfig,
    extract_row_payload,
    extract_select_value,
    extract_tab_id,
    extract_text_value,
    render_data_table,
    render_provenance_strip,
    render_section_header,
    render_state_view,
    render_workspace_header,
    run_async_section,
)


def test_all_six_page_states_and_empty_reasons_render() -> None:
    """Verify all six lifecycle states and empty-state reasons construct UI elements."""
    client = Client(page("/test_pres_states"))
    try:
        with client:
            for state in PageStateKind:
                elem = render_state_view(state, title=f"Title {state.value}", message="Msg")
                assert elem is not None
            for reason in EmptyStateReason:
                elem = render_state_view(PageStateKind.EMPTY, reason=reason)
                assert elem is not None
    finally:
        client.delete()


def test_headers_provenance_and_table_components() -> None:
    """Verify section headers, provenance strip, and typed table config rendering."""
    meta = SectionMeta(
        section_id="sec-1",
        title="Net Worth",
        subtitle="Monthly trajectory",
        source_label="gold.core_monthly_fact",
        methodology_note="Market net worth minus liabilities.",
    )
    cfg = TableConfig(
        columns=(
            TableColumnSpec(name="month", label="Month", field="month"),
            TableColumnSpec(name="val", label="Value", field="val", align="right", numeric=True),
        ),
        title="Monthly Balances",
        row_key="month",
    )
    client = Client(page("/test_pres_headers"))
    try:
        with client:
            hdr = render_workspace_header(
                "Overview", badge_label="READY", badge_tone=BadgeTone.SUCCESS
            )
            sec = render_section_header(meta)
            strip = render_provenance_strip(
                period_label="FY 2025-26",
                as_of_label="2026-03-31",
                run_id="run-1234",
                compatibility_status="COMPATIBLE",
            )
            tbl = render_data_table([{"month": "2026-03", "val": 100.0}], cfg)
            assert hdr is not None
            assert sec is not None
            assert strip is not None
            assert tbl is not None
    finally:
        client.delete()


def test_event_payload_narrowing() -> None:
    """Verify opaque NiceGUI event objects narrow cleanly into primitives."""
    assert extract_tab_id(SimpleNamespace(value="expenses")) == "expenses"
    assert extract_tab_id({"name": "budget"}) == "budget"
    assert extract_tab_id(SimpleNamespace(value="   ")) is None

    assert extract_select_value(SimpleNamespace(value="INR_INR")) == "INR_INR"
    assert extract_select_value({"id": "fy_2026"}) == "fy_2026"
    assert extract_select_value(SimpleNamespace(value=42)) == "42"
    assert extract_select_value(None) is None

    assert extract_text_value(SimpleNamespace(value="salary")) == "salary"
    assert extract_text_value(None, default="all") == "all"

    assert extract_row_payload({"row": {"isin": "INE001", "val": 10}}) == {
        "isin": "INE001",
        "val": 10,
    }
    assert extract_row_payload([{}, {"isin": "INE002"}]) == {"isin": "INE002"}
    assert extract_row_payload("raw") is None


def test_run_async_section_success_and_failure() -> None:
    """Verify async loader transitions to READY on success and FAILED on exception."""
    client = Client(page("/test_pres_async"))
    try:
        with client:
            container = ui.column()
        rendered: list[str] = []

        async def _exercise() -> None:
            status_ok = await run_async_section(
                container,
                lambda: "payload-ok",
                lambda data: rendered.append(data),
            )
            assert status_ok == AsyncSectionStatus.READY
            assert rendered == ["payload-ok"]

            def _boom() -> str:
                raise RuntimeError("warehouse offline")

            status_err = await run_async_section(
                container,
                _boom,
                lambda data: rendered.append(data),
            )
            assert status_err == AsyncSectionStatus.FAILED

        asyncio.run(_exercise())
    finally:
        client.delete()
