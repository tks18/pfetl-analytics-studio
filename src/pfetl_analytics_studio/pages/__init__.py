"""Pages package compatibility shim for PFETL Analytics Studio.

Owns
----
- Re-exports ``render_domain_workspace`` from ``presentation.pages`` for workspace routes.

Does not own
------------
- Raw SQL execution, direct database connections, or financial formula computation.
"""

from __future__ import annotations

from pfetl_analytics_studio.presentation.pages import render_domain_workspace

__all__ = ["render_domain_workspace"]
