"""Semantic dataset registry and curated foundational dataset catalog."""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from pfetl_analytics_studio.semantic.datasets.contracts import DatasetSpec
from pfetl_analytics_studio.semantic.datasets.household import HOUSEHOLD_DATASETS
from pfetl_analytics_studio.semantic.datasets.investments import INVESTMENTS_DATASETS
from pfetl_analytics_studio.semantic.datasets.tax import TAX_DATASETS
from pfetl_analytics_studio.semantic.datasets.wealth import WEALTH_DATASETS


class DatasetRegistry:
    """Registry managing validated semantic dataset descriptors."""

    def __init__(self, initial: Iterable[DatasetSpec] = ()) -> None:
        """Initialize dataset registry optionally populated with initial specs.

        Parameters
        ----------
        initial : Iterable[DatasetSpec], optional
            Initial dataset descriptors to register cleanly.
        """
        self._datasets: dict[str, DatasetSpec] = {}
        for spec in initial:
            self.register(spec)

    def register(self, spec: DatasetSpec) -> None:
        """Register a new dataset descriptor, rejecting duplicate IDs.

        Parameters
        ----------
        spec : DatasetSpec
            Dataset descriptor to add.

        Raises
        ------
        ValueError
            If ``spec.id`` is empty or already registered.
        """
        if not spec.id.strip():
            raise ValueError("DatasetSpec id cannot be empty.")
        if spec.id in self._datasets:
            raise ValueError(f"Duplicate dataset ID registered: '{spec.id}'.")
        self._datasets[spec.id] = spec

    def get(self, dataset_id: str) -> DatasetSpec:
        """Retrieve a registered dataset by ID.

        Parameters
        ----------
        dataset_id : str
            Registered dataset identifier.

        Returns
        -------
        DatasetSpec
            Registered dataset specification.

        Raises
        ------
        KeyError
            If ``dataset_id`` is not registered.
        """
        if dataset_id not in self._datasets:
            raise KeyError(f"Unknown semantic dataset ID: '{dataset_id}'.")
        return self._datasets[dataset_id]

    def has(self, dataset_id: str) -> bool:
        """Check whether ``dataset_id`` exists in the registry."""
        return dataset_id in self._datasets

    def list_datasets(self, domain: str | None = None) -> list[DatasetSpec]:
        """Return registered datasets, optionally filtered by analytical domain."""
        specs = list(self._datasets.values())
        if domain is not None:
            target = domain.strip().lower()
            specs = [s for s in specs if s.domain.lower() == target]
        return sorted(specs, key=lambda s: s.id)

    def validate_dimensions(self, dataset_id: str, dimensions: Sequence[str]) -> None:
        """Ensure all requested grouping dimensions are approved for ``dataset_id``.

        Parameters
        ----------
        dataset_id : str
            Target registered dataset identifier.
        dimensions : Sequence[str]
            Candidate grouping dimension names.

        Raises
        ------
        KeyError
            If ``dataset_id`` is not registered.
        ValueError
            If any requested dimension is not in ``allowed_dimensions``.
        """
        ds = self.get(dataset_id)
        allowed = set(ds.allowed_dimensions)
        invalid = [d for d in dimensions if d not in allowed]
        if invalid:
            raise ValueError(
                f"Disallowed dimension(s) for dataset '{dataset_id}': {', '.join(invalid)}."
            )


FOUNDATIONAL_DATASETS: tuple[DatasetSpec, ...] = (
    *HOUSEHOLD_DATASETS,
    *WEALTH_DATASETS,
    *INVESTMENTS_DATASETS,
    *TAX_DATASETS,
)

DEFAULT_DATASETS = DatasetRegistry(FOUNDATIONAL_DATASETS)

__all__ = [
    "DEFAULT_DATASETS",
    "FOUNDATIONAL_DATASETS",
    "DatasetRegistry",
]
