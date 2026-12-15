"""Unit and boundary tests for framework-neutral visualization contracts."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest
from nicegui import Client
from nicegui.page import page
from pydantic import ValidationError

from pfetl_analytics_studio.contracts import SurfaceId, VisualId
from pfetl_analytics_studio.presentation.components import render_figure_spec
from pfetl_analytics_studio.reports.models import RenderedChartBlock
from pfetl_analytics_studio.visualization import (
    AxisSemantics,
    ClickAction,
    EmptyVisualReason,
    EmptyVisualState,
    FigureSpec,
    InteractionSpec,
    SelectionMode,
    SemanticColorRole,
    TooltipFieldSpec,
    TooltipSpec,
    ValueSemantic,
    VisualFamily,
    build_attribution_figure_spec,
    build_flow_figure_spec,
    build_hierarchy_figure_spec,
    build_risk_reward_figure_spec,
    build_target_progress_figure_spec,
    build_trend_figure_spec,
)


def test_closed_enums_and_axis_semantics() -> None:
    """Verify closed VisualFamily, SemanticColorRole, and ValueSemantic coverage."""
    assert len(VisualFamily) == 15
    assert len(SemanticColorRole) == 11
    assert len(ValueSemantic) == 7
    axis = AxisSemantics(
        title="Net Worth", value_semantic=ValueSemantic.CURRENCY, include_zero=True
    )
    assert axis.value_semantic == ValueSemantic.CURRENCY
    assert axis.include_zero is True


def test_interaction_and_tooltip_validation() -> None:
    """Verify invalid interaction targets and duplicate tooltip keys are rejected."""
    with pytest.raises(ValidationError):
        InteractionSpec(click_action=ClickAction.DRILL, drill_target=None)
    with pytest.raises(ValidationError):
        InteractionSpec(click_action=ClickAction.NAVIGATE, route_target="   ")
    with pytest.raises(ValidationError):
        InteractionSpec(click_action=ClickAction.FILTER, semantic_key="")

    ok_inter = InteractionSpec(
        selection_mode=SelectionMode.SINGLE,
        click_action=ClickAction.DRILL,
        drill_target="lot_detail",
        semantic_key="lot_id",
    )
    assert ok_inter.drill_target == "lot_detail"

    with pytest.raises(ValidationError):
        TooltipSpec(
            fields=(
                TooltipFieldSpec(key="amt", label="Amount", value_key="y"),
                TooltipFieldSpec(key="amt", label="Duplicate", value_key="y2"),
            )
        )


def test_figure_spec_validation_and_serialization() -> None:
    """Verify FigureSpec validates visual_id, empty-state exclusivity, and deterministic JSON."""
    with pytest.raises(ValidationError):
        FigureSpec(visual_id=VisualId("  "), family=VisualFamily.TREND)

    with pytest.raises(ValidationError):
        FigureSpec(
            visual_id=VisualId("overview_trend"),
            family=VisualFamily.TREND,
            payload={"data": []},
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="Empty",
            ),
        )

    spec = FigureSpec(
        visual_id=VisualId("overview_net_worth_attribution"),
        family=VisualFamily.ATTRIBUTION,
        title="Net Worth Attribution",
        payload={"data": [{"type": "waterfall", "x": ["Open", "Close"], "y": [100, 120]}]},
        source_surfaces=(SurfaceId("gold.core_monthly_fact"),),
        value_semantics=(ValueSemantic.CURRENCY,),
        color_roles=(SemanticColorRole.POSITIVE,),
    )
    serialized = spec.to_serializable_dict()
    assert serialized["visual_id"] == "overview_net_worth_attribution"
    assert serialized["family"] == "attribution"
    assert serialized["is_empty"] is False
    assert serialized["source_surfaces"] == ["gold.core_monthly_fact"]


def test_six_representative_families_and_dual_consumers() -> None:
    """Verify six semantic families build FigureSpec and render in both UI and reports."""
    surf = (SurfaceId("gold.core_monthly_fact"),)
    specs = [
        build_trend_figure_spec(
            visual_id=VisualId("overview_nw_trend"),
            title="Net Worth Trend",
            dates=["2026-01", "2026-02"],
            values=[1000.0, 1100.0],
            source_surfaces=surf,
        ),
        build_attribution_figure_spec(
            visual_id=VisualId("overview_attribution"),
            title="Attribution Bridge",
            steps=[("Open", 1000.0), ("Return", 100.0)],
            source_surfaces=surf,
        ),
        build_flow_figure_spec(
            visual_id=VisualId("overview_money_flow"),
            title="Money Flow",
            labels=["Salary", "Expense"],
            sources=[0],
            targets=[1],
            values=[500.0],
            source_surfaces=surf,
        ),
        build_hierarchy_figure_spec(
            visual_id=VisualId("investments_hierarchy"),
            title="Asset Hierarchy",
            labels=["Portfolio", "Equity"],
            parents=["", "Portfolio"],
            values=[800.0, 800.0],
            source_surfaces=(SurfaceId("gold.investment_by_class"),),
        ),
        build_target_progress_figure_spec(
            visual_id=VisualId("fire_target_gauge"),
            title="FI Progress",
            actual=68.5,
            target=100.0,
            source_surfaces=(SurfaceId("gold.wealth_fire_analytics"),),
        ),
        build_risk_reward_figure_spec(
            visual_id=VisualId("investments_risk_reward"),
            title="Risk vs Return",
            labels=["Equity"],
            risks=[14.2],
            returns=[16.8],
            source_surfaces=(SurfaceId("gold.investment_by_class"),),
        ),
    ]
    assert {s.family for s in specs} == {
        VisualFamily.TREND,
        VisualFamily.ATTRIBUTION,
        VisualFamily.FLOW,
        VisualFamily.HIERARCHY,
        VisualFamily.TARGET_PROGRESS,
        VisualFamily.RISK_REWARD,
    }

    empty_gauge = build_target_progress_figure_spec(
        visual_id=VisualId("fire_target_gauge_empty"),
        title="FI Progress",
        actual=None,
        target=100.0,
        source_surfaces=(SurfaceId("gold.wealth_fire_analytics"),),
    )
    assert empty_gauge.is_empty is True
    assert empty_gauge.empty_state is not None
    assert empty_gauge.empty_state.reason == EmptyVisualReason.ALL_VALUES_NULL

    # Headless report consumer (zero NiceGUI)
    for spec in specs:
        block = RenderedChartBlock.from_figure_spec(
            block_id=f"blk_{spec.visual_id}",
            source_id=str(spec.visual_id),
            spec=spec,
        )
        assert block.title == spec.title
        assert block.source_tables == tuple(str(s) for s in spec.source_surfaces)
        assert "data" in block.figure_dict

    # Presentation UI consumer
    client = Client(page("/test_viz_contracts"))
    try:
        with client:
            for spec in [*specs, empty_gauge]:
                card = render_figure_spec(spec)
                assert card is not None
    finally:
        client.delete()


def test_visualization_package_boundaries_and_zero_any() -> None:
    """Enforce zero NiceGUI/ui/DB/persistence imports and zero Any/suppressions in visualization/."""
    viz_root = (
        Path(__file__).resolve().parents[2] / "src" / "pfetl_analytics_studio" / "visualization"
    )
    forbidden_prefixes = (
        "nicegui",
        "pfetl_analytics_studio.ui",
        "pfetl_analytics_studio.presentation",
        "pfetl_analytics_studio.pages",
        "pfetl_analytics_studio.persistence",
        "sqlite3",
        "duckdb",
    )
    for py_file in sorted(viz_root.rglob("*.py")):
        src = py_file.read_text(encoding="utf-8")
        assert "type: ignore" not in src
        assert "pyright: ignore" not in src
        tree = ast.parse(src, filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(forbidden_prefixes)
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith(forbidden_prefixes)
                for alias in node.names:
                    assert alias.name != "Any"
                    assert alias.name not in ("DuckDBReader", "ControlPlaneReader")
