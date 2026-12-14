"""Unit tests for ``semantic.datasets`` contracts and registry validation."""

from __future__ import annotations

import pytest

from pfetl_analytics_studio.semantic.datasets import (
    DEFAULT_DATASETS,
    DatasetRegistry,
    DatasetSpec,
)
from pfetl_analytics_studio.semantic.filters import FilterField


def _sample_dataset(dataset_id: str = "sample_ds", domain: str = "Wealth") -> DatasetSpec:
    """Create a minimal valid ``DatasetSpec`` fixture."""
    return DatasetSpec(
        id=dataset_id,
        physical_table="gold.sample_ds",
        label="Sample Dataset",
        domain=domain,
        grain="Month",
        date_field="MONTH_END_DATE",
        default_dimensions=("MONTH_END_DATE",),
        allowed_dimensions=("MONTH_END_DATE", "ASSET_GROUP"),
        allowed_filters=(FilterField.ASSET_GROUP,),
    )


def test_dataset_registry_crud_and_domain_filter() -> None:
    """Verify registration, lookup, domain filtering, and dimension validation."""
    reg = DatasetRegistry([_sample_dataset("b_ds", "Wealth"), _sample_dataset("a_ds", "Household")])
    assert reg.has("a_ds")
    assert not reg.has("missing")
    assert [d.id for d in reg.list_datasets()] == ["a_ds", "b_ds"]
    assert [d.id for d in reg.list_datasets(domain="wealth")] == ["b_ds"]

    reg.validate_dimensions("a_ds", ["MONTH_END_DATE"])
    with pytest.raises(ValueError, match="Disallowed dimension"):
        reg.validate_dimensions("a_ds", ["UNKNOWN_DIM"])
    with pytest.raises(KeyError, match="Unknown semantic dataset ID"):
        reg.get("missing")


def test_dataset_registry_rejects_empty_and_duplicate_ids() -> None:
    """Reject blank or duplicate dataset identifiers."""
    with pytest.raises(ValueError, match="cannot be empty"):
        DatasetRegistry([_sample_dataset("  ")])
    with pytest.raises(ValueError, match="Duplicate dataset ID"):
        DatasetRegistry([_sample_dataset("dup"), _sample_dataset("dup")])


def test_default_datasets_cover_core_domains() -> None:
    """Verify default catalog exposes expected core domain datasets."""
    assert DEFAULT_DATASETS.has("core_monthly_fact")
    assert DEFAULT_DATASETS.has("investment_portfolio_summary")
    assert DEFAULT_DATASETS.has("tax_financial_year_summary")
