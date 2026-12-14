"""Semantic metric registry enforcing additivity and dimension safety."""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from pfetl_analytics_studio.semantic.datasets import DEFAULT_DATASETS, DatasetRegistry
from pfetl_analytics_studio.semantic.metrics.contracts import (
    MetricAggregation,
    MetricSpec,
)
from pfetl_analytics_studio.semantic.metrics.fire import FIRE_FOUNDATIONAL_METRICS
from pfetl_analytics_studio.semantic.metrics.household import (
    HOUSEHOLD_ENRICHMENT_METRICS,
    HOUSEHOLD_FOUNDATIONAL_METRICS,
)
from pfetl_analytics_studio.semantic.metrics.investments import (
    INVESTMENTS_ENRICHMENT_METRICS,
    INVESTMENTS_FOUNDATIONAL_METRICS,
)
from pfetl_analytics_studio.semantic.metrics.overview import OVERVIEW_FOUNDATIONAL_METRICS
from pfetl_analytics_studio.semantic.metrics.tax import (
    TAX_ENRICHMENT_METRICS,
    TAX_FOUNDATIONAL_METRICS,
)
from pfetl_analytics_studio.semantic.metrics.wealth import (
    WEALTH_ENRICHMENT_METRICS,
    WEALTH_FOUNDATIONAL_METRICS,
)


class MetricRegistry:
    """Validated catalog of reusable semantic metrics bound to approved datasets."""

    def __init__(
        self,
        dataset_registry: DatasetRegistry,
        initial: Iterable[MetricSpec] = (),
    ) -> None:
        """Initialize metric registry bound to a ``DatasetRegistry``.

        Parameters
        ----------
        dataset_registry : DatasetRegistry
            Dataset registry against which metric datasets and dimensions are validated.
        initial : Iterable[MetricSpec], optional
            Initial metric specs to register immediately.
        """
        self.dataset_registry = dataset_registry
        self._metrics: dict[str, MetricSpec] = {}
        for spec in initial:
            self.register(spec)

    def register(self, spec: MetricSpec) -> None:
        """Register a ``MetricSpec``, enforcing unique IDs and valid dataset/dimensions.

        Parameters
        ----------
        spec : MetricSpec
            Metric descriptor to register.

        Raises
        ------
        ValueError
            If ID is duplicated or allowed dimensions violate the backing ``DatasetSpec``.
        KeyError
            If target ``spec.dataset`` is missing from ``dataset_registry``.
        """
        if spec.id in self._metrics:
            raise ValueError(f"Duplicate metric ID registered: '{spec.id}'.")
        self.dataset_registry.validate_dimensions(spec.dataset, spec.allowed_dimensions)
        self._metrics[spec.id] = spec

    def get(self, metric_id: str) -> MetricSpec:
        """Retrieve a registered ``MetricSpec`` by ID."""
        if metric_id not in self._metrics:
            raise KeyError(f"Unknown metric ID: '{metric_id}'.")
        return self._metrics[metric_id]

    def has(self, metric_id: str) -> bool:
        """Check whether ``metric_id`` exists in this registry."""
        return metric_id in self._metrics

    def list_metrics(self, dataset_id: str | None = None) -> list[MetricSpec]:
        """List registered metrics, optionally filtered by dataset ID."""
        items = list(self._metrics.values())
        if dataset_id is not None:
            items = [m for m in items if m.dataset == dataset_id]
        return sorted(items, key=lambda m: m.id)

    def validate_query(
        self,
        metric_id: str,
        dimensions: Sequence[str] = (),
        requested_aggregation: MetricAggregation | None = None,
    ) -> MetricSpec:
        """Validate a metric query's dimensions and aggregation semantics.

        Parameters
        ----------
        metric_id : str
            Target registered metric identifier.
        dimensions : Sequence[str], optional
            Requested grouping dimensions.
        requested_aggregation : MetricAggregation | None, optional
            Explicit aggregation requested by caller/explorer; defaults to metric default.

        Returns
        -------
        MetricSpec
            Validated ``MetricSpec`` ready for SQL compilation.

        Raises
        ------
        ValueError
            If dimensions are disallowed or a non-additive metric is aggregated unsafely.
        """
        spec = self.get(metric_id)
        allowed_dims = set(spec.allowed_dimensions)
        bad_dims = [d for d in dimensions if d not in allowed_dims]
        if bad_dims:
            raise ValueError(
                f"Metric '{metric_id}' does not permit dimension(s): {', '.join(bad_dims)}."
            )
        self.dataset_registry.validate_dimensions(spec.dataset, dimensions)

        agg = requested_aggregation if requested_aggregation is not None else spec.aggregation
        if not spec.additive and agg in (MetricAggregation.SUM, MetricAggregation.AVG):
            raise ValueError(
                f"Metric '{metric_id}' is non-additive and cannot be aggregated with '{agg.value}'."
            )
        if spec.aggregation == MetricAggregation.NONE and agg not in (
            MetricAggregation.NONE,
            MetricAggregation.LATEST,
        ):
            raise ValueError(
                f"Metric '{metric_id}' requires native grain ('none'/'latest'), "
                f"rejected '{agg.value}'."
            )
        return spec


FOUNDATIONAL_METRICS: tuple[MetricSpec, ...] = (
    *OVERVIEW_FOUNDATIONAL_METRICS,
    *HOUSEHOLD_FOUNDATIONAL_METRICS,
    *WEALTH_FOUNDATIONAL_METRICS,
    *FIRE_FOUNDATIONAL_METRICS,
    *INVESTMENTS_FOUNDATIONAL_METRICS,
    *TAX_FOUNDATIONAL_METRICS,
)

ENRICHMENT_METRICS: tuple[MetricSpec, ...] = (
    *INVESTMENTS_ENRICHMENT_METRICS,
    *TAX_ENRICHMENT_METRICS,
    *HOUSEHOLD_ENRICHMENT_METRICS,
    *WEALTH_ENRICHMENT_METRICS,
)

DEFAULT_METRICS = MetricRegistry(
    DEFAULT_DATASETS,
    (*FOUNDATIONAL_METRICS, *ENRICHMENT_METRICS),
)

__all__ = [
    "DEFAULT_METRICS",
    "ENRICHMENT_METRICS",
    "FOUNDATIONAL_METRICS",
    "MetricRegistry",
]
