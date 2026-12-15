"""Tests for reusable visualization primitives and deterministic visual-regression seeds."""

from __future__ import annotations

import pytest

from pfetl_analytics_studio.contracts import SurfaceId, VisualId
from pfetl_analytics_studio.visualization import (
    AttributionStep,
    ClickAction,
    ComparisonBarSeriesSpec,
    CompositionSeriesSpec,
    DensityMatrix,
    FlowLink,
    FlowNode,
    HierarchyNode,
    InteractionSpec,
    LollipopItem,
    PlotlyFigure,
    ProgressBand,
    QuadrantPoint,
    ReconciliationDeltaRow,
    ReferenceBandSpec,
    SelectionMode,
    SemanticColorRole,
    TooltipFieldSpec,
    TooltipSpec,
    TrendSeriesSpec,
    ValueSemantic,
    VisualFamily,
    WaterfallStepKind,
    build_attribution_waterfall,
    build_composition_donut,
    build_flow_sankey,
    build_grouped_comparison_bars,
    build_hierarchy_sunburst,
    build_hierarchy_treemap,
    build_matched_unmatched_comparison,
    build_ranked_lollipop,
    build_reconciliation_bridge,
    build_risk_quadrant,
    build_stacked_composition,
    build_target_bullet,
    build_target_gauge,
    build_temporal_heatmap,
    build_trend_area,
    build_trend_lines,
)


def build_visual_regression_seeds() -> dict[str, PlotlyFigure]:
    """Build deterministic seed figures across all ten confirmed primitive families."""
    surf = (SurfaceId("gold.core_monthly_fact"),)
    return {
        "trend": build_trend_lines(
            visual_id=VisualId("seed_trend"),
            title="Seed Net Worth Trend",
            x=["2026-01", "2026-02", "2026-03"],
            series=[
                TrendSeriesSpec(
                    name="Actual",
                    y=(1000.0, None, 1200.0),
                    role=SemanticColorRole.PRIMARY_SERIES,
                ),
                TrendSeriesSpec(
                    name="Prior",
                    y=(900.0, 950.0, 1000.0),
                    role=SemanticColorRole.COMPARISON_SERIES,
                    dash="dash",
                ),
            ],
            target_value=1150.0,
            reference_bands=[ReferenceBandSpec(label="Goal Band", y0=1100.0, y1=1250.0)],
            source_surfaces=surf,
            tooltip=TooltipSpec(
                fields=(TooltipFieldSpec(key="val", label="Value", value_key="y"),)
            ),
            interaction=InteractionSpec(
                selection_mode=SelectionMode.SINGLE,
                click_action=ClickAction.NAVIGATE,
                route_target="/wealth",
            ),
        ),
        "comparison": build_grouped_comparison_bars(
            visual_id=VisualId("seed_comparison"),
            title="Seed Income vs Expense",
            categories=["Jan", "Feb"],
            series=[
                ComparisonBarSeriesSpec(name="Current", values=(100.0, 120.0)),
                ComparisonBarSeriesSpec(
                    name="Comparison",
                    values=(90.0, 110.0),
                    role=SemanticColorRole.COMPARISON_SERIES,
                ),
            ],
            source_surfaces=surf,
        ),
        "composition": build_stacked_composition(
            visual_id=VisualId("seed_composition"),
            title="Seed Asset Split 100%",
            categories=["Q1", "Q2"],
            series=[
                CompositionSeriesSpec(name="Equity", values=(70.0, 80.0)),
                CompositionSeriesSpec(
                    name="Debt",
                    values=(30.0, 20.0),
                    role=SemanticColorRole.BENCHMARK,
                ),
            ],
            normalize_pct=True,
            source_surfaces=surf,
        ),
        "hierarchy": build_hierarchy_sunburst(
            visual_id=VisualId("seed_hierarchy"),
            title="Seed Asset Hierarchy",
            nodes=[
                HierarchyNode(node_id="root", label="Portfolio", value=100.0),
                HierarchyNode(
                    node_id="eq",
                    parent_id="root",
                    label="Equity",
                    value=70.0,
                    color_role=SemanticColorRole.PRIMARY_SERIES,
                ),
                HierarchyNode(
                    node_id="debt",
                    parent_id="root",
                    label="Debt",
                    value=30.0,
                    color_role=SemanticColorRole.BENCHMARK,
                ),
            ],
            source_surfaces=(SurfaceId("gold.investment_by_class"),),
        ),
        "flow": build_flow_sankey(
            visual_id=VisualId("seed_flow"),
            title="Seed Cashflow Sankey",
            nodes=[
                FlowNode(node_id="inc", label="Income", color_role=SemanticColorRole.POSITIVE),
                FlowNode(node_id="exp", label="Expense", color_role=SemanticColorRole.NEGATIVE),
                FlowNode(node_id="sav", label="Savings", color_role=SemanticColorRole.TARGET),
            ],
            links=[
                FlowLink(source_id="inc", target_id="exp", value=60.0),
                FlowLink(source_id="inc", target_id="sav", value=40.0),
            ],
            value_semantic=ValueSemantic.CURRENCY,
            source_surfaces=surf,
        ),
        "attribution": build_attribution_waterfall(
            visual_id=VisualId("seed_attribution"),
            title="Seed Attribution Waterfall",
            steps=[
                AttributionStep(label="Opening", value=100.0, kind=WaterfallStepKind.OPENING_TOTAL),
                AttributionStep(label="Savings", value=25.0, kind=WaterfallStepKind.POSITIVE_STEP),
                AttributionStep(label="Market", value=-5.0, kind=WaterfallStepKind.NEGATIVE_STEP),
                AttributionStep(label="Closing", value=120.0, kind=WaterfallStepKind.CLOSING_TOTAL),
            ],
            source_surfaces=surf,
        ),
        "risk_reward": build_risk_quadrant(
            visual_id=VisualId("seed_risk"),
            title="Seed Risk vs Return",
            points=[
                QuadrantPoint(
                    label="Core Equity",
                    x=14.0,
                    y=18.0,
                    size=22.0,
                    color_role=SemanticColorRole.POSITIVE,
                ),
                QuadrantPoint(
                    label="Debt Fund",
                    x=4.0,
                    y=7.0,
                    size=14.0,
                    color_role=SemanticColorRole.BENCHMARK,
                ),
            ],
            x_reference=10.0,
            y_reference=12.0,
            quadrant_labels=("Low Risk / High", "High Risk / High", "Low / Low", "High / Low"),
            source_surfaces=(SurfaceId("gold.investment_by_class"),),
        ),
        "temporal_density": build_temporal_heatmap(
            visual_id=VisualId("seed_density"),
            title="Seed Spend Heatmap",
            matrix=DensityMatrix(
                x_labels=("Mon", "Tue"),
                y_labels=("W1", "W2"),
                z_values=((100.0, None), (200.0, 150.0)),
            ),
            source_surfaces=surf,
        ),
        "target_progress": build_target_gauge(
            visual_id=VisualId("seed_target"),
            title="Seed FI Progress",
            current=72.5,
            target=100.0,
            bands=[ProgressBand(low=0.0, high=50.0, role=SemanticColorRole.WARNING)],
            source_surfaces=(SurfaceId("gold.wealth_fire_analytics"),),
        ),
        "reconciliation": build_reconciliation_bridge(
            visual_id=VisualId("seed_recon"),
            title="Seed Tax Reconciliation",
            opening_label="Reported",
            opening_value=500.0,
            adjustments=[("TDS Gap", -50.0)],
            closing_label="Reconciled",
            closing_value=450.0,
            source_surfaces=(SurfaceId("gold.tax_reconciliation"),),
        ),
    }


def test_visual_regression_seeds_cover_all_confirmed_families() -> None:
    """Verify deterministic visual-regression seeds compile cleanly across ten families."""
    seeds_a = build_visual_regression_seeds()
    seeds_b = build_visual_regression_seeds()
    assert len(seeds_a) == 10
    for key, fig_a in seeds_a.items():
        fig_b = seeds_b[key]
        assert not fig_a.is_empty
        assert fig_a.to_plotly_dict() == fig_b.to_plotly_dict()


def test_primitive_variants_empty_null_and_validation() -> None:
    """Verify empty inputs, null gaps, lollipop, donut, treemap, bullet, and validation."""
    empty_trend = build_trend_lines(
        visual_id=VisualId("empty_trend"),
        title="Empty",
        x=[],
        series=[],
    )
    assert empty_trend.is_empty

    area_fig = build_trend_area(
        visual_id=VisualId("area_trend"),
        title="Stacked Area",
        x=["2026-01", "2026-02"],
        series=[TrendSeriesSpec(name="A", y=(10.0, 20.0))],
        stacked=True,
    )
    assert area_fig.family == VisualFamily.TREND
    assert area_fig.data[0]["stackgroup"] == "one"

    lollipop = build_ranked_lollipop(
        visual_id=VisualId("lollipop"),
        title="Ranked Lollipop",
        items=[
            LollipopItem(label="Low", value=10.0),
            LollipopItem(label="High", value=50.0, role=SemanticColorRole.POSITIVE),
            LollipopItem(label="Null", value=None),
        ],
    )
    assert not lollipop.is_empty

    donut = build_composition_donut(
        visual_id=VisualId("donut"),
        title="Donut",
        labels=["Eq", "Debt"],
        values=[75.0, 25.0],
    )
    assert donut.data[0]["type"] == "pie"

    treemap = build_hierarchy_treemap(
        visual_id=VisualId("treemap"),
        title="Treemap",
        nodes=[HierarchyNode(node_id="r", label="All", value=100.0)],
    )
    assert treemap.data[0]["type"] == "treemap"

    with pytest.raises(ValueError):
        build_hierarchy_sunburst(
            visual_id=VisualId("bad_hier"),
            title="Bad",
            nodes=[HierarchyNode(node_id="c", parent_id="missing", label="C", value=10.0)],
        )

    bullet = build_target_bullet(
        visual_id=VisualId("bullet"),
        title="Bullet",
        current=65.0,
        target=80.0,
    )
    assert not bullet.is_empty

    empty_gauge = build_target_gauge(
        visual_id=VisualId("null_gauge"),
        title="Null Gauge",
        current=None,
    )
    assert empty_gauge.is_empty

    matched_cmp = build_matched_unmatched_comparison(
        visual_id=VisualId("matched_cmp"),
        title="Matched vs Expected",
        rows=[ReconciliationDeltaRow(label="FY26", expected_amount=100.0, observed_amount=95.0)],
    )
    assert len(matched_cmp.data) == 2
