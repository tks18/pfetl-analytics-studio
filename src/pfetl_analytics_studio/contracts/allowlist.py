"""Structured schema for approved Category A and Category B typing suppressions.

Represents
----------
- Pydantic validation models for ``.planning/studio-2.0/typing-suppression-allowlist.json``.
- Category C (internal contract mismatch) is structurally excluded by
  ``SuppressionCategory = Literal["A", "B"]``.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SuppressionCategory = Literal["A", "B"]
SuppressionChecker = Literal["mypy", "pyright", "pylint", "ruff"]


class SuppressionAllowlistEntry(BaseModel):
    """Single approved Category A or B suppression allowlist record."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    path: str = Field(min_length=1)
    checker: SuppressionChecker
    code: str = Field(min_length=1)
    category: SuppressionCategory
    reason: str = Field(min_length=1)
    owner: str = Field(min_length=1)
    removal_condition: str = Field(min_length=1)
    upstream_issue: str | None = None


def _empty_entries() -> list[SuppressionAllowlistEntry]:
    """Return a typed empty list for default allowlist entries."""
    return []


class SuppressionAllowlist(BaseModel):
    """Root manifest model for approved typing/lint suppressions."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    schema_version: int = Field(ge=1)
    entries: list[SuppressionAllowlistEntry] = Field(default_factory=_empty_entries)


__all__ = [
    "SuppressionAllowlist",
    "SuppressionAllowlistEntry",
    "SuppressionCategory",
    "SuppressionChecker",
]
