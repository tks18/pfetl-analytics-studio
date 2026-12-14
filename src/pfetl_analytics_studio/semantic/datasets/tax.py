"""Tax semantic dataset definitions."""

from __future__ import annotations

from pfetl_analytics_studio.semantic.datasets.contracts import DatasetSpec
from pfetl_analytics_studio.semantic.filters import FilterField

TAX_DATASETS: tuple[DatasetSpec, ...] = (
    DatasetSpec(
        id="tax_financial_year_summary",
        physical_table="gold.tax_financial_year_summary",
        label="Tax Financial Year Summary",
        domain="Tax",
        grain="FY",
        date_field="FY",
        default_dimensions=("FY",),
        allowed_dimensions=("FY",),
        allowed_filters=(FilterField.FY,),
        description="Annual tax cockpit combining ledger income, investment gains, and exposure.",
    ),
)

__all__ = ["TAX_DATASETS"]
