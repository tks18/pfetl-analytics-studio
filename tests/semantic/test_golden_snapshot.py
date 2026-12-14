"""Golden snapshot parity tests for semantic dataset and metric registries."""

from __future__ import annotations

import json
from pathlib import Path

from pfetl_analytics_studio.semantic import (
    DEFAULT_DATASETS,
    DEFAULT_METRICS,
    FOUNDATIONAL_DATASETS,
    FOUNDATIONAL_METRICS,
)

SNAPSHOT_PATH = Path(__file__).with_name("golden_semantic_snapshot.json")


def test_semantic_registries_match_golden_snapshot() -> None:
    """Ensure decomposed domain modules produce identical datasets and metrics."""
    expected = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))

    actual_found_ds = sorted(d.id for d in FOUNDATIONAL_DATASETS)
    actual_ds = [
        d.model_dump(mode="json")
        for d in sorted(DEFAULT_DATASETS.list_datasets(), key=lambda x: x.id)
    ]
    actual_found_metrics = sorted(m.id for m in FOUNDATIONAL_METRICS)
    actual_metrics = [
        m.model_dump(mode="json")
        for m in sorted(DEFAULT_METRICS.list_metrics(), key=lambda x: x.id)
    ]

    assert actual_found_ds == expected["foundational_dataset_ids"]
    assert actual_ds == expected["datasets"]
    assert actual_found_metrics == expected["foundational_metric_ids"]
    assert actual_metrics == expected["metrics"]
