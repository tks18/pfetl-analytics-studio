"""Centralized locale-aware numeric, tick, and hover-safe formatting for Plotly.

Owns
----
- INR (`Cr`/`L` + Indian comma grouping) and ISO currency formatting (`format_currency`).
- Percent, ratio, months, date, and `ValueSemantic` formatting (`format_semantic_value`).
- Deterministic Plotly axis tick generators (`currency_ticks`, `percent_ticks`).
- Safe HTML hover label escaping (`escape_hover_text`).

Does not own
------------
- NiceGUI widgets or financial domain aggregations.
"""

from __future__ import annotations

import html
from collections.abc import Sequence
from datetime import date

from pfetl_analytics_studio.semantic.metrics import MetricFormat
from pfetl_analytics_studio.visualization.contracts import ValueSemantic

_CURRENCY_SYMBOLS: dict[str, str] = {
    "INR_INR": "₹",
    "INR": "₹",
    "USD_USD": "$",
    "USD": "$",
    "EUR_EUR": "€",
    "EUR": "€",
    "GBP_GBP": "£",
    "GBP": "£",
}


def currency_symbol(currency_id: str | None) -> str:
    """Resolve short display symbol from PFETL ``DEFAULT_CURRENCY_ID`` tokens."""
    if not currency_id:
        return "₹"
    token = currency_id.strip().upper()
    if token in _CURRENCY_SYMBOLS:
        return _CURRENCY_SYMBOLS[token]
    base = token.split("_", 1)[0]
    return _CURRENCY_SYMBOLS.get(base, f"{base} ")


def _format_indian_integer(abs_int: int) -> str:
    """Format a non-negative integer using Indian ``12,34,56,789`` grouping."""
    digits = str(abs_int)
    if len(digits) <= 3:
        return digits
    head = digits[:-3]
    tail = digits[-3:]
    groups: list[str] = []
    while len(head) > 2:
        groups.append(head[-2:])
        head = head[:-2]
    if head:
        groups.append(head)
    groups.reverse()
    return ",".join(groups) + "," + tail


def format_currency(
    value: float | None,
    currency_id: str | None = "INR_INR",
    *,
    compact: bool = True,
    signed: bool = False,
    decimals: int = 2,
) -> str:
    """Format a monetary amount with optional Indian ``Cr``/``L`` compact scaling."""
    if value is None:
        return "—"
    sym = currency_symbol(currency_id)
    sign = "-" if value < 0 else ("+" if signed and value > 0 else "")
    mag = abs(float(value))
    is_inr = sym == "₹"

    if compact:
        if is_inr:
            if mag >= 1e7:
                return f"{sign}{sym}{mag / 1e7:.{decimals}f} Cr"
            if mag >= 1e5:
                return f"{sign}{sym}{mag / 1e5:.{decimals}f} L"
            if mag >= 1e3:
                return f"{sign}{sym}{mag / 1e3:.1f}K"
        else:
            if mag >= 1e9:
                return f"{sign}{sym}{mag / 1e9:.{decimals}f}B"
            if mag >= 1e6:
                return f"{sign}{sym}{mag / 1e6:.{decimals}f}M"
            if mag >= 1e3:
                return f"{sign}{sym}{mag / 1e3:.1f}K"

    rounded = round(mag)
    grouped = _format_indian_integer(rounded) if is_inr else f"{rounded:,}"
    return f"{sign}{sym}{grouped}"


def format_percent(
    fraction: float | None,
    *,
    decimals: int = 1,
    signed: bool = False,
) -> str:
    """Format a fractional Gold percentage (``0.6752`` -> ``'67.5%'``)."""
    if fraction is None:
        return "—"
    pct = float(fraction) * 100.0
    if signed:
        return f"{pct:+.{decimals}f}%"
    return f"{pct:,.{decimals}f}%"


def format_ratio(
    value: float | None,
    *,
    decimals: int = 2,
    suffix: str = "x",
) -> str:
    """Format a scalar multiplier or concentration score cleanly."""
    if value is None:
        return "—"
    return f"{float(value):,.{decimals}f}{suffix}"


def format_months(value: float | None, *, decimals: int = 1) -> str:
    """Format months-of-runway float cleanly (``88.4 mos``)."""
    if value is None:
        return "—"
    return f"{float(value):,.{decimals}f} mos"


def format_compact_axis_value(value: float, currency_id: str | None = "INR_INR") -> str:
    """Format an axis tick value using locale-aware compact currency notation."""
    return format_currency(value, currency_id=currency_id, compact=True, decimals=1)


def to_percent_points(value: float | None, *, is_fraction: bool = True) -> float | None:
    """Convert a percentage value to 0..100 percentage points explicitly."""
    if value is None:
        return None
    val = float(value)
    return val * 100.0 if is_fraction else val


def format_metric_value(
    value: float | date | str | None,
    fmt: MetricFormat,
    currency_id: str | None = "INR_INR",
    *,
    compact: bool = True,
    unit_suffix: str = "",
) -> str:
    """Format a typed metric value cleanly according to its ``MetricFormat``."""
    if value is None:
        return "Unavailable"
    if isinstance(value, date):
        return value.strftime("%b %Y")
    if isinstance(value, str):
        return value

    num = float(value)
    if fmt == MetricFormat.CURRENCY:
        return format_currency(num, currency_id=currency_id, compact=compact)
    if fmt == MetricFormat.PERCENT:
        return format_percent(num, decimals=1)
    if fmt == MetricFormat.RATIO:
        return format_ratio(num, decimals=2, suffix=unit_suffix or "x")
    if fmt == MetricFormat.INTEGER:
        return f"{int(round(num)):,}{unit_suffix}"
    if fmt == MetricFormat.DATE:
        return str(value)
    if unit_suffix == " mos":
        return format_months(num)
    return f"{num:,.2f}{unit_suffix}"


def format_semantic_value(
    value: float | int | date | str | None,
    semantic: ValueSemantic,
    *,
    currency_id: str | None = "INR_INR",
    null_label: str = "N/A",
) -> str:
    """Format a scalar value according to a ``ValueSemantic`` contract."""
    if value is None:
        return null_label
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, str):
        return value
    num = float(value)
    if semantic == ValueSemantic.CURRENCY:
        return format_currency(num, currency_id=currency_id, compact=True)
    if semantic == ValueSemantic.PERCENT:
        return format_percent(num, decimals=1)
    if semantic == ValueSemantic.RATIO:
        return format_ratio(num, decimals=2)
    if semantic == ValueSemantic.COUNT:
        return f"{int(round(num)):,}"
    if semantic == ValueSemantic.MONTHS:
        return format_months(num)
    return str(value)


def currency_ticks(
    values: Sequence[float | None],
    currency_id: str = "INR_INR",
    *,
    include_zero: bool = False,
    steps: int = 5,
) -> tuple[list[float], list[str]] | None:
    """Compute evenly spaced compact currency axis ticks preserving zero-value ranges."""
    clean = [float(v) for v in values if v is not None]
    if not clean:
        return None
    low = min(clean)
    high = max(clean)
    if include_zero:
        low = min(low, 0.0)
        high = max(high, 0.0)
    if low == high:
        pad = abs(high) * 0.1 or 1.0
        low -= pad
        high += pad
    count = max(2, steps)
    step = (high - low) / (count - 1)
    tickvals = [low + i * step for i in range(count)]
    ticktext = [format_compact_axis_value(val, currency_id=currency_id) for val in tickvals]
    return tickvals, ticktext


def percent_ticks(
    values: Sequence[float | None],
    *,
    steps: int = 5,
    is_fraction: bool = False,
) -> tuple[list[float], list[str]] | None:
    """Compute evenly spaced percentage axis ticks."""
    clean = [float(v) * (100.0 if is_fraction else 1.0) for v in values if v is not None]
    if not clean:
        return None
    low = min(clean)
    high = max(clean)
    if low == high:
        low -= 5.0
        high += 5.0
    count = max(2, steps)
    step = (high - low) / (count - 1)
    tickvals = [low + i * step for i in range(count)]
    ticktext = [f"{val:.1f}%" for val in tickvals]
    return tickvals, ticktext


def escape_hover_text(text: str) -> str:
    """Escape untrusted or source-derived labels before embedding in Plotly hover HTML."""
    return html.escape(text, quote=True)


__all__ = [
    "currency_symbol",
    "currency_ticks",
    "escape_hover_text",
    "format_compact_axis_value",
    "format_currency",
    "format_metric_value",
    "format_months",
    "format_percent",
    "format_ratio",
    "format_semantic_value",
    "percent_ticks",
    "to_percent_points",
]
