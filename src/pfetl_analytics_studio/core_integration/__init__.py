"""Delegated PFETL Core execution integration package.

Owns
----
- Core executable discovery, fingerprinting, capability probing, and preference persistence.
- Managed server ownership detection and shared cross-process refresh interlock.
- Platform-aware subprocess policy suppressing console windows on Windows.
- Server-lifetime pipeline refresh coordinator and exact-profile desktop GUI launcher.

Does not own
------------
- NiceGUI rendering (owned by `ui/core_integration.py`).
- Core financial logic, configuration editing, or database schema mutation.
"""

from __future__ import annotations

from pfetl_analytics_studio.core_integration.diagnostics import (
    DiagnosticKind,
    DiagnosticRunResult,
    DoctorSummary,
    LocalReadinessSnapshot,
    ParsedDiagnosticTable,
    ProfileFolders,
    format_byte_size,
    inspect_local_readiness,
    open_local_folder,
    parse_doctor_summary,
    parse_rich_tables,
    resolve_profile_folders,
    run_core_diagnostic,
)
from pfetl_analytics_studio.core_integration.models import (
    MAX_HISTORY_ENTRIES,
    CapabilityStatus,
    CoordinatorSnapshot,
    CoordinatorState,
    CoreCapability,
    CoreCommand,
    CoreExecutableHistoryEntry,
    CoreIntegrationPreferences,
    CoreOwnershipMode,
    CoreSelection,
    ExecutableFingerprint,
    LaunchKind,
    ResolutionMode,
    SemanticVersion,
    TerminalOutcome,
    format_supported_range,
    parse_semantic_version,
)
from pfetl_analytics_studio.core_integration.ownership import (
    CORE_PARENT_EXE_ENV,
    CORE_PARENT_MODE_ENV,
    CORE_PARENT_PID_ENV,
    OWNER_CORE,
    OWNER_TRAY,
    STUDIO_OWNER_ENV,
    ParentCoreHost,
    RefreshInterlock,
    build_refresh_lock_path,
    detect_ownership_mode,
    is_refresh_interlock_held,
    read_parent_core_host,
)
from pfetl_analytics_studio.core_integration.preferences import (
    PREFERENCE_KEY,
    CorePreferenceRepository,
)
from pfetl_analytics_studio.core_integration.preflight import (
    PreflightBaseline,
    PreflightCheckResult,
    compute_file_sha256,
    run_refresh_preflight,
    verify_local_naive_run_window,
)
from pfetl_analytics_studio.core_integration.process import (
    BoundedLogBuffer,
    ProbeResult,
    build_sanitized_child_env,
    build_subprocess_creation_flags,
    can_break_away_from_current_job,
    focus_process_main_window,
    run_bounded_probe,
    sanitize_log_line,
)
from pfetl_analytics_studio.core_integration.progress import (
    CompletedPhase,
    LogSeverity,
    PhaseProgressTracker,
    PipelineProgressSnapshot,
    classify_log_severity,
)
from pfetl_analytics_studio.core_integration.resolver import (
    CORE_EXE_ENV_OVERRIDE,
    CoreBundleError,
    DiscoveredCore,
    build_parent_core_command,
    compute_executable_fingerprint,
    discover_core_executables,
    probe_command_capabilities,
    probe_command_version,
    resolve_core_candidates,
    verify_command_identity_unchanged,
)
from pfetl_analytics_studio.core_integration.service import (
    ActionResult,
    CoreRefreshCoordinator,
    OperationLeaseGate,
)

__all__ = [
    "CORE_EXE_ENV_OVERRIDE",
    "CORE_PARENT_EXE_ENV",
    "CORE_PARENT_MODE_ENV",
    "CORE_PARENT_PID_ENV",
    "MAX_HISTORY_ENTRIES",
    "OWNER_CORE",
    "OWNER_TRAY",
    "PREFERENCE_KEY",
    "STUDIO_OWNER_ENV",
    "ActionResult",
    "BoundedLogBuffer",
    "CapabilityStatus",
    "CompletedPhase",
    "CoordinatorSnapshot",
    "CoordinatorState",
    "CoreBundleError",
    "CoreCapability",
    "CoreCommand",
    "CoreExecutableHistoryEntry",
    "CoreIntegrationPreferences",
    "CoreOwnershipMode",
    "CorePreferenceRepository",
    "CoreRefreshCoordinator",
    "CoreSelection",
    "DiagnosticKind",
    "DiagnosticRunResult",
    "DiscoveredCore",
    "DoctorSummary",
    "ExecutableFingerprint",
    "LaunchKind",
    "LocalReadinessSnapshot",
    "LogSeverity",
    "OperationLeaseGate",
    "ParentCoreHost",
    "ParsedDiagnosticTable",
    "PhaseProgressTracker",
    "PipelineProgressSnapshot",
    "PreflightBaseline",
    "PreflightCheckResult",
    "ProbeResult",
    "ProfileFolders",
    "RefreshInterlock",
    "ResolutionMode",
    "SemanticVersion",
    "TerminalOutcome",
    "build_parent_core_command",
    "build_refresh_lock_path",
    "build_sanitized_child_env",
    "build_subprocess_creation_flags",
    "can_break_away_from_current_job",
    "classify_log_severity",
    "compute_executable_fingerprint",
    "compute_file_sha256",
    "detect_ownership_mode",
    "discover_core_executables",
    "focus_process_main_window",
    "format_byte_size",
    "format_supported_range",
    "inspect_local_readiness",
    "is_refresh_interlock_held",
    "open_local_folder",
    "parse_doctor_summary",
    "parse_rich_tables",
    "parse_semantic_version",
    "probe_command_capabilities",
    "probe_command_version",
    "read_parent_core_host",
    "resolve_core_candidates",
    "resolve_profile_folders",
    "run_bounded_probe",
    "run_core_diagnostic",
    "run_refresh_preflight",
    "sanitize_log_line",
    "verify_command_identity_unchanged",
    "verify_local_naive_run_window",
]
