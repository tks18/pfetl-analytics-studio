"""Finite spacing scale and system-wide analytical density modes.

Owns
----
- `SpacingRole` and `SPACING_SCALE` (`space_xs` .. `space_section`).
- `DensityMode` (`COMFORTABLE`, `COMPACT`) and card padding/gap tokens.

Does not own
------------
- Per-page ad-hoc density toggles or raw CSS injection.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class SpacingRole(StrEnum):
    """Closed spacing roles shared across pages and reusable components."""

    SPACE_XS = "space_xs"
    SPACE_SM = "space_sm"
    SPACE_MD = "space_md"
    SPACE_LG = "space_lg"
    SPACE_XL = "space_xl"
    SPACE_SECTION = "space_section"


SPACING_SCALE: dict[SpacingRole, str] = {
    SpacingRole.SPACE_XS: "4px",
    SpacingRole.SPACE_SM: "8px",
    SpacingRole.SPACE_MD: "12px",
    SpacingRole.SPACE_LG: "16px",
    SpacingRole.SPACE_XL: "24px",
    SpacingRole.SPACE_SECTION: "32px",
}


class DensityMode(StrEnum):
    """System-wide analytical density setting."""

    COMPACT = "compact"
    COMFORTABLE = "comfortable"


@dataclass(frozen=True, slots=True)
class DensitySpec:
    """Padding and gap tokens associated with a ``DensityMode``."""

    card_padding: str
    grid_gap: str
    table_cell_padding: str


DENSITY_SPECS: dict[DensityMode, DensitySpec] = {
    DensityMode.COMPACT: DensitySpec(
        card_padding="16px",
        grid_gap="16px",
        table_cell_padding="6px 12px",
    ),
    DensityMode.COMFORTABLE: DensitySpec(
        card_padding="20px",
        grid_gap="20px",
        table_cell_padding="10px 14px",
    ),
}


__all__ = [
    "DENSITY_SPECS",
    "DensityMode",
    "DensitySpec",
    "SPACING_SCALE",
    "SpacingRole",
]
