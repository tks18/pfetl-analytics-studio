"""Operations & Control Plane analytics domain: runs, sources, providers, and forensics.

Owns
----
- `OperationsAnalytics` facade service and all operations/forensics DTOs.
- Subpackages for `runs`, `sources`, `providers`, and `forensics`.

Does not own
------------
- Cross-domain coercion or capability probes (`analytics.shared`).
- NiceGUI operations page components (`pages/operations.py`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.operations.models import (
    ArtifactEventFilter,
    ArtifactEventRecord,
    ArtifactEventsSnapshot,
    ForensicContext,
    ForensicError,
    ForensicEvent,
    ForensicEventFilter,
    ForensicEventsSnapshot,
    ForensicSummarySnapshot,
    LayerContractSummary,
    OperationRunRecord,
    OperationsSnapshot,
    OperationTreeNode,
    ProviderRequestFilter,
    ProviderRequestRecord,
    ProviderRequestsSnapshot,
    RunFailureRecord,
    RunFailuresSnapshot,
    RunHistoryFilter,
    RunSyncSummary,
    SnapshotDiffEntry,
    SnapshotDiffResult,
    SnapshotPayloadRecord,
    SourceFileRecord,
    SourcePayloadResult,
    SourceRegistryFilter,
    SourceRegistrySnapshot,
    TableRowCountRecord,
    WarehouseHealthSnapshot,
)
from pfetl_analytics_studio.analytics.operations.service import OperationsAnalytics

__all__ = [
    "ArtifactEventFilter",
    "ArtifactEventRecord",
    "ArtifactEventsSnapshot",
    "ForensicContext",
    "ForensicError",
    "ForensicEvent",
    "ForensicEventFilter",
    "ForensicEventsSnapshot",
    "ForensicSummarySnapshot",
    "LayerContractSummary",
    "OperationRunRecord",
    "OperationTreeNode",
    "OperationsAnalytics",
    "OperationsSnapshot",
    "ProviderRequestFilter",
    "ProviderRequestRecord",
    "ProviderRequestsSnapshot",
    "RunFailureRecord",
    "RunFailuresSnapshot",
    "RunHistoryFilter",
    "RunSyncSummary",
    "SnapshotDiffEntry",
    "SnapshotDiffResult",
    "SnapshotPayloadRecord",
    "SourceFileRecord",
    "SourcePayloadResult",
    "SourceRegistryFilter",
    "SourceRegistrySnapshot",
    "TableRowCountRecord",
    "WarehouseHealthSnapshot",
]
