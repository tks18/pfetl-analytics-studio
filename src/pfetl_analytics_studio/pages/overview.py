"""Compatibility shim re-exporting ``render_overview_page`` from presentation."""

from __future__ import annotations

from pfetl_analytics_studio.presentation.pages.overview import render_overview_page

__all__ = ["render_overview_page"]
