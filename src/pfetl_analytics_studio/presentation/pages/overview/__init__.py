"""Overview cockpit presentation page package.

Owns
----
- Route-level Overview cockpit composer (`render_overview_page`), KPI strip,
  and analytical section layout.

Does not own
------------
- Overview Gold SQL queries (`analytics.overview`) or raw Plotly figure builders (`ui/`).
"""

from __future__ import annotations

from pfetl_analytics_studio.presentation.pages.overview.page import render_overview_page

__all__ = ["render_overview_page"]
