"""Semantic identifier and financial quantity type contracts.

Identifier Policy
-----------------
- ``NewType`` is used for cross-boundary string identifiers that share the same
  runtime primitive and carry real interchange risk across modules:
  ``ProfileId``, ``RunId``, ``MetricId``, ``DatasetId``, ``SurfaceId``,
  ``ReportId``, and ``SavedViewId``.
- Plain type aliases are used for local identifiers (``BlockId``) and semantic
  numeric/currency annotations (``CurrencyCode``, ``MonetaryAmount``,
  ``PercentageValue``, ``RatioValue``) where wrapper classes would add
  ceremony without preventing cross-domain bugs.
"""

from __future__ import annotations

from typing import NewType

ProfileId = NewType("ProfileId", str)
RunId = NewType("RunId", str)
MetricId = NewType("MetricId", str)
DatasetId = NewType("DatasetId", str)
SurfaceId = NewType("SurfaceId", str)
ReportId = NewType("ReportId", str)
SavedViewId = NewType("SavedViewId", str)
VisualId = NewType("VisualId", str)

type BlockId = str
type CurrencyCode = str
type MonetaryAmount = float
type PercentageValue = float
type RatioValue = float

__all__ = [
    "BlockId",
    "CurrencyCode",
    "DatasetId",
    "MetricId",
    "MonetaryAmount",
    "PercentageValue",
    "ProfileId",
    "RatioValue",
    "ReportId",
    "RunId",
    "SavedViewId",
    "SurfaceId",
    "VisualId",
]
