"""PFETL Analytics Studio package initialization.

Local-first, read-only analytical companion to Personal Finance ETL.

Owns
----
- Top-level package version metadata and Studio namespace initialization.

Does not own
-------------
- Direct PFETL Core ingestion, reconciliation, or financial truth mutation.
"""

from __future__ import annotations

__version__ = "1.3.0"

__all__ = ["__version__"]
