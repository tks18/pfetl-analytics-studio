"""Display formatting helpers for resolved periods and comparison windows."""

from __future__ import annotations

from pfetl_analytics_studio.semantic.periods.models import (
    PRESET_LABELS,
    ComparisonPeriod,
    PeriodContext,
    PeriodPreset,
)


def preset_display_name(preset: PeriodPreset) -> str:
    """Return human-readable label for a ``PeriodPreset``."""
    return PRESET_LABELS.get(preset, preset.value)


def format_period_label(context: PeriodContext) -> str:
    """Format a concise UI badge string describing an active ``PeriodContext``."""
    if context.is_empty or context.start_date is None or context.end_date is None:
        return f"{context.label} (No data)"
    return f"{context.label} ({context.start_date.isoformat()} to {context.end_date.isoformat()})"


def format_comparison_label(comparison: ComparisonPeriod | None) -> str | None:
    """Format a concise comparison window label for active comparison badges."""
    if comparison is None:
        return None
    if comparison.is_empty or comparison.start_date is None or comparison.end_date is None:
        return f"{comparison.label} (Unavailable)"
    return (
        f"{comparison.label} "
        f"({comparison.start_date.isoformat()} to {comparison.end_date.isoformat()})"
    )


__all__ = [
    "format_comparison_label",
    "format_period_label",
    "preset_display_name",
]
