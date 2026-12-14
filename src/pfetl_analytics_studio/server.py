"""Compatibility shim re-exporting ``runtime.server`` lifecycle utilities."""

from __future__ import annotations

from pfetl_analytics_studio.runtime.server import (
    ALLOWED_LOOPBACKS,
    StudioServerConfig,
    append_startup_log,
    build_health_payload,
    is_runtime_metadata_live,
    probe_healthz,
    read_runtime_metadata,
    register_health_endpoint,
    remove_runtime_metadata,
    resolve_loopback_port,
    run_server,
    studio_log_dir,
    validate_loopback_host,
    validate_startup_preflight,
    write_runtime_metadata,
)

__all__ = [
    "ALLOWED_LOOPBACKS",
    "StudioServerConfig",
    "append_startup_log",
    "build_health_payload",
    "is_runtime_metadata_live",
    "probe_healthz",
    "read_runtime_metadata",
    "register_health_endpoint",
    "remove_runtime_metadata",
    "resolve_loopback_port",
    "run_server",
    "studio_log_dir",
    "validate_loopback_host",
    "validate_startup_preflight",
    "write_runtime_metadata",
]
