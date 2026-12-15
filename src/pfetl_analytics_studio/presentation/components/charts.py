"""Reusable chart panel component wrapper for presentation pages.

Owns
----
- `chart_panel` export for rendering Plotly figures inside styled presentation containers.

Does not own
------------
- Raw Plotly figure dictionary construction or DuckDB queries.
"""

from __future__ import annotations

from pfetl_analytics_studio.ui.charts import chart_panel

__all__ = ["chart_panel"]
