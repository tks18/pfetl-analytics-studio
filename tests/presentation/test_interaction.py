"""Tests for finalized tooltip/interaction contracts, event normalization, and visual states."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from nicegui import Client
from nicegui.page import page
from pydantic import ValidationError

from pfetl_analytics_studio.contracts import SurfaceId, VisualId
from pfetl_analytics_studio.presentation.components import (
    BadgeTone,
    ChartPanelModel,
    InsightItem,
    InteractionDispatcher,
    LocalInteractionState,
    PageStateKind,
    VisualActionKind,
    VisualSelection,
    normalize_plotly_click_event,
    render_chart_panel,
    render_insight_strip,
    render_interaction_chips,
)
from pfetl_analytics_studio.semantic import FilterField
from pfetl_analytics_studio.visualization import (
    ClickAction,
    DrillTargetSpec,
    FilterMappingSpec,
    InteractionSpec,
    PersistenceScope,
    SelectionMode,
    SelectionScope,
    TooltipFieldSpec,
    TooltipLayer,
    TooltipSpec,
    ValueSemantic,
    build_trend_figure_spec,
)
from pfetl_analytics_studio.visualization.plotly import compile_hover_template


def test_interaction_contracts_and_validation() -> None:
    """Verify SelectionScope, PersistenceScope, FilterMappingSpec, and DrillTargetSpec."""
    inter_filter = InteractionSpec(
        selection_mode=SelectionMode.SINGLE,
        selection_scope=SelectionScope.TAB,
        persistence_scope=PersistenceScope.TAB_SESSION,
        click_action=ClickAction.FILTER,
        cross_filter=True,
        filter_mapping=FilterMappingSpec(
            source_dimension="category",
            target_field=FilterField.EXPENSE_GROUP,
            affected_visuals=(VisualId("expense_table"),),
        ),
    )
    assert inter_filter.filter_mapping is not None
    assert inter_filter.filter_mapping.target_field == FilterField.EXPENSE_GROUP

    inter_drill = InteractionSpec(
        click_action=ClickAction.DRILL,
        drill_spec=DrillTargetSpec(
            destination_kind="dialog",
            destination_id="lot_detail_dialog",
            id_fields=("lot_id",),
            row_limit=100,
        ),
    )
    assert inter_drill.drill_spec is not None
    assert inter_drill.drill_spec.row_limit == 100

    with pytest.raises(ValidationError):
        InteractionSpec(click_action=ClickAction.FILTER)
    with pytest.raises(ValidationError):
        InteractionSpec(click_action=ClickAction.DRILL)


def test_tooltip_layers_and_completeness_hover() -> None:
    """Verify multi-layer TooltipSpec and uncertainty/completeness preservation."""
    tooltip = TooltipSpec(
        fields=(
            TooltipFieldSpec(
                key="amount",
                label="Amount",
                value_key="y",
                semantic=ValueSemantic.CURRENCY,
                layer=TooltipLayer.PRIMARY,
                emphasized=True,
            ),
            TooltipFieldSpec(
                key="benchmark",
                label="Benchmark",
                value_key="bm",
                semantic=ValueSemantic.PERCENT,
                layer=TooltipLayer.CONTEXT,
                null_label="Benchmark not available",
            ),
            TooltipFieldSpec(
                key="delta",
                label="YoY Delta",
                value_key="delta",
                semantic=ValueSemantic.PERCENT,
                layer=TooltipLayer.CHANGE,
                comparison_label="vs Prior FY",
                is_comparison=True,
            ),
        ),
        completeness_indicator="Tax estimate incomplete",
    )
    hover = compile_hover_template(tooltip)
    assert hover is not None
    assert "<b>Amount:</b> %{y}" in hover
    assert "Tax estimate incomplete" in hover


def test_normalize_plotly_click_event_variants() -> None:
    """Verify raw NiceGUI/Plotly events normalize cleanly into VisualSelection."""
    vid = VisualId("allocation_sunburst")
    raw_points = SimpleNamespace(
        args={
            "points": [
                {
                    "pointNumber": 2,
                    "label": "Equity",
                    "curveName": "Allocation",
                    "customdata": {"isin": "INE001"},
                }
            ]
        }
    )
    sel = normalize_plotly_click_event(vid, raw_points, semantic_key="isin")
    assert sel is not None
    assert sel.point_index == 2
    assert sel.category == "Equity"
    assert sel.series == "Allocation"
    assert sel.semantic_value == "INE001"

    assert normalize_plotly_click_event(vid, None) is None
    assert normalize_plotly_click_event(vid, {"points": []}) is None
    assert normalize_plotly_click_event(vid, "invalid") is None


def test_local_state_dispatcher_and_chips_isolated_from_global_filters() -> None:
    """Verify select/toggle-reset, linked filter/drill/navigate, and active chips."""
    vid = VisualId("expense_bar")
    state = LocalInteractionState()
    filtered: list[tuple[FilterField, str]] = []
    drilled: list[str] = []
    navigated: list[str] = []

    dispatcher = InteractionDispatcher(
        state,
        on_filter=lambda mapping, s: filtered.append((mapping.target_field, str(s.semantic_value))),
        on_drill=lambda target, _s: drilled.append(
            target.destination_id if isinstance(target, DrillTargetSpec) else target
        ),
        on_navigate=lambda route, _s: navigated.append(route),
    )

    filter_spec = InteractionSpec(
        selection_mode=SelectionMode.SINGLE,
        selection_scope=SelectionScope.TAB,
        click_action=ClickAction.FILTER,
        filter_mapping=FilterMappingSpec(
            source_dimension="group",
            target_field=FilterField.EXPENSE_GROUP,
        ),
    )
    sel = VisualSelection(visual_id=vid, category="Housing", semantic_value="Housing")

    # Select -> active
    dispatcher.dispatch(filter_spec, sel)
    assert len(state.active_entries(scope=SelectionScope.TAB)) == 1
    assert filtered == [(FilterField.EXPENSE_GROUP, "Housing")]

    # Click same item -> toggle off
    dispatcher.dispatch(filter_spec, sel)
    assert len(state.active_entries()) == 0

    # Re-select + drill + navigate
    dispatcher.dispatch(filter_spec, sel)
    dispatcher.dispatch(
        InteractionSpec(click_action=ClickAction.DRILL, drill_target="tx_table"),
        sel,
    )
    dispatcher.dispatch(
        InteractionSpec(click_action=ClickAction.NAVIGATE, route_id="/household"),
        sel,
    )
    assert drilled == ["tx_table"]
    assert navigated == ["/household"]

    client = Client(page("/test_interaction_chips"))
    try:
        with client:
            chips = render_interaction_chips(state)
            assert chips is not None
            state.clear_all()
            assert len(state.active_entries()) == 0
    finally:
        client.delete()


def test_visual_regression_interaction_and_completeness_states() -> None:
    """Render unselected, selected, warning/incomplete, and active-filter regression states."""
    spec = build_trend_figure_spec(
        visual_id=VisualId("vr_interact"),
        title="Portfolio vs Benchmark",
        dates=["2026-01", "2026-02"],
        values=[100.0, 115.0],
        source_surfaces=(SurfaceId("gold.investment_by_portfolio"),),
    )
    state = LocalInteractionState()
    state.select(
        VisualSelection(
            visual_id=VisualId("vr_interact"), category="2026-02", semantic_value="2026-02"
        ),
        scope=SelectionScope.TAB,
    )

    client = Client(page("/test_vr_interaction"))
    try:
        with client:
            # 1. Active local filter chip bar
            render_interaction_chips(state)
            # 2. Warning/incomplete diagnostic strip
            render_insight_strip(
                [
                    InsightItem(
                        insight_id="inc_warn",
                        severity=BadgeTone.WARNING,
                        headline="Benchmark Unavailable",
                        explanation="FX estimate incomplete for selected month.",
                    )
                ]
            )
            # 3. Unselected / Selected chart panels
            render_chart_panel(
                ChartPanelModel(
                    visual_id=VisualId("vr_interact"),
                    title="Portfolio vs Benchmark",
                    figure=spec,
                    actions=(VisualActionKind.DRILL,),
                    drill_route="/investments",
                )
            )
            render_chart_panel(
                ChartPanelModel(
                    visual_id=VisualId("vr_interact_empty"),
                    title="Empty Horizon",
                    state=PageStateKind.EMPTY,
                )
            )
        assert len(client.elements) > 5
    finally:
        client.delete()
