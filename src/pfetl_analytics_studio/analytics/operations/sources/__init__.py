"""Operations source registry, artifact events, diffs, and payload streaming queries.

Owns
----
- Control Plane queries for source files, artifact events, snapshot diffs, and payload downloads.

Does not own
------------
- Operations service orchestration (`analytics.operations.service`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.operations.sources.queries import (
    build_sources_kpis,
    compute_structural_json_diff,
    query_artifact_events,
    query_payload_availability,
    query_payload_availability_map,
    query_snapshot_payload,
    query_source_payload_bytes,
    query_source_registry,
    stream_source_payload_to_file,
)

__all__ = [
    "build_sources_kpis",
    "compute_structural_json_diff",
    "query_artifact_events",
    "query_payload_availability",
    "query_payload_availability_map",
    "query_snapshot_payload",
    "query_source_payload_bytes",
    "query_source_registry",
    "stream_source_payload_to_file",
]
