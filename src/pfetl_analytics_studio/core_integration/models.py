"""Typed domain contracts, enums, and semantic version parsing for Core integration.

Owns
----
- Resolution mode, launch kind, ownership mode, capability, and coordinator state enums.
- Strict whole-token semantic version parsing and compatibility range checks.
- Immutable Pydantic records for commands, capabilities, selections, history, and snapshots.

Does not own
------------
- Subprocess execution or Windows creation flags (owned by `process.py`).
- Executable discovery or probing (owned by `resolver.py`).
- Persistence or UI rendering (owned by `preferences.py` and `ui/core_integration.py`).
"""

from __future__ import annotations

import re
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

MAX_HISTORY_ENTRIES = 10
MIN_SUPPORTED_CORE_VERSION: tuple[int, int, int] = (13, 0, 3)
MAX_EXCLUSIVE_CORE_MAJOR = 14

_STRICT_SEMVER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")


class ResolutionMode(StrEnum):
    """User-selected strategy for locating a local PFETL Core executable."""

    AUTOMATIC = "automatic"
    GLOBAL_CLI = "global_cli"
    EXPLICIT_FILE = "explicit_file"
    PYTHON_ENV = "python_env"
    BUNDLED_PORTABLE = "bundled_portable"
    DEV_CHECKOUT = "dev_checkout"


class LaunchKind(StrEnum):
    """Classification of a Studio-initiated Core subprocess invocation."""

    PROBE = "probe"
    RUN = "run"
    GUI = "gui"


class CoreOwnershipMode(StrEnum):
    """Process ownership model controlling lifecycle and refresh interlock behavior."""

    STANDALONE = "standalone"
    TRAY_MANAGED = "tray_managed"
    CORE_MANAGED = "core_managed"
    UNKNOWN_MANAGED = "unknown_managed"


class CapabilityStatus(StrEnum):
    """Outcome classification of validating a discovered Core executable."""

    SUPPORTED = "supported"
    UNSUPPORTED = "unsupported"
    UNAVAILABLE = "unavailable"
    ERROR = "error"


class CoordinatorState(StrEnum):
    """Lifecycle states of the server-owned delegated pipeline refresh coordinator."""

    IDLE = "idle"
    PREPARING = "preparing"
    RUNNING = "running"
    VERIFYING = "verifying"
    RELOADING = "reloading"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    RECOVERY_REQUIRED = "recovery_required"


class TerminalOutcome(StrEnum):
    """Terminal result classification reported after a refresh attempt completes."""

    SUCCEEDED = "succeeded"
    COMMITTED_WITH_WARNING = "committed_with_warning"
    FAILED_UNCHANGED = "failed_unchanged"
    FAILED_PREFLIGHT = "failed_preflight"
    RECOVERY_REQUIRED = "recovery_required"


class SemanticVersion(BaseModel):
    """Immutable numeric semantic version supporting strict ordering comparisons."""

    model_config = ConfigDict(frozen=True)

    major: int
    minor: int
    patch: int

    def as_tuple(self) -> tuple[int, int, int]:
        """Return `(major, minor, patch)` numeric comparison tuple."""
        return (self.major, self.minor, self.patch)

    def format(self) -> str:
        """Return canonical dotted representation without a leading prefix."""
        return f"{self.major}.{self.minor}.{self.patch}"

    def is_supported_core(self) -> bool:
        """Return True when this version falls inside the supported compatibility window."""
        return (
            self.as_tuple() >= MIN_SUPPORTED_CORE_VERSION and self.major < MAX_EXCLUSIVE_CORE_MAJOR
        )

    def __str__(self) -> str:
        """Return canonical dotted version string."""
        return self.format()


def parse_semantic_version(
    raw: str | None,
    *,
    required_prefix: str = "",
) -> SemanticVersion | None:
    """Parse a strict whole-token semantic version string.

    Rejects partial substring matches, trailing pre-release/build suffixes, and
    missing literal identity prefixes when `required_prefix` is supplied.
    """
    if raw is None:
        return None
    text = raw.strip()
    if not text:
        return None
    if required_prefix:
        if not text.startswith(required_prefix):
            return None
        token = text[len(required_prefix) :].strip()
    else:
        token = text

    match = _STRICT_SEMVER_RE.fullmatch(token)
    if match is None:
        return None
    return SemanticVersion(
        major=int(match.group(1)),
        minor=int(match.group(2)),
        patch=int(match.group(3)),
    )


def format_supported_range() -> str:
    """Return a human-readable description of the supported Core compatibility window."""
    min_str = ".".join(str(part) for part in MIN_SUPPORTED_CORE_VERSION)
    return f">={min_str}, <{MAX_EXCLUSIVE_CORE_MAJOR}.0.0"


class ExecutableFingerprint(BaseModel):
    """Filesystem identity snapshot used to detect executable replacement or upgrade."""

    model_config = ConfigDict(frozen=True)

    canonical_path: str
    size_bytes: int
    mtime_ns: int


class CoreCommand(BaseModel):
    """Validated immutable launch specification derived from typed discovery rules."""

    model_config = ConfigDict(frozen=True)

    source: str
    mode: ResolutionMode
    executable_path: str
    argv_prefix: tuple[str, ...]
    launch_kind_label: str = "executable"
    fingerprint: ExecutableFingerprint | None = None


class CoreCapability(BaseModel):
    """Verified runtime capability report produced by bounded Core CLI probes."""

    model_config = ConfigDict(frozen=True)

    version: SemanticVersion | None = None
    raw_version: str = ""
    can_run: bool = False
    can_open_exact_gui: bool = False
    checked_at: datetime
    status: CapabilityStatus
    reason: str = ""


class CoreSelection(BaseModel):
    """User-confirmed active Core installation and its last verified capability report."""

    model_config = ConfigDict(frozen=True)

    mode: ResolutionMode
    command: CoreCommand
    capability: CoreCapability
    confirmed_at: datetime


class CoreExecutableHistoryEntry(BaseModel):
    """Remembered executable record stored in the bounded most-recently-used list."""

    model_config = ConfigDict(frozen=True)

    mode: ResolutionMode
    source: str
    path: str
    launch_kind_label: str = "executable"
    version: str = ""
    can_run: bool = False
    can_open_exact_gui: bool = False
    last_selected_at: datetime


class CoreIntegrationPreferences(BaseModel):
    """Persisted Core integration settings stored inside Studio's preference table."""

    model_config = ConfigDict(frozen=True)

    mode: ResolutionMode = ResolutionMode.AUTOMATIC
    active_selection: CoreSelection | None = None
    history: tuple[CoreExecutableHistoryEntry, ...] = Field(default_factory=tuple)


class CoordinatorSnapshot(BaseModel):
    """Immutable UI-facing status snapshot exposed by the refresh coordinator."""

    model_config = ConfigDict(frozen=True)

    state: CoordinatorState = CoordinatorState.IDLE
    owner_mode: CoreOwnershipMode = CoreOwnershipMode.STANDALONE
    attempt_id: str | None = None
    profile_id: str | None = None
    profile_label: str = ""
    started_at_utc: datetime | None = None
    elapsed_seconds: float = 0.0
    stage_label: str = "Idle"
    log_lines: tuple[str, ...] = Field(default_factory=tuple)
    structured_logs: tuple[tuple[str, str], ...] = Field(default_factory=tuple)
    log_cursor: int = 0
    current_phase: str = ""
    current_phase_pct: float | None = None
    completed_phases: tuple[str, ...] = Field(default_factory=tuple)
    warning_count: int = 0
    error_count: int = 0
    exit_code: int | None = None
    outcome: TerminalOutcome | None = None
    headline: str = ""
    detail: str = ""
    remediation: str = ""
    verified_run_id: str | None = None
    warning_note: str = ""
    outcome_dismissed: bool = False

    @property
    def is_busy(self) -> bool:
        """Return True while ordinary Studio operations must remain gated."""
        return self.state in {
            CoordinatorState.PREPARING,
            CoordinatorState.RUNNING,
            CoordinatorState.VERIFYING,
            CoordinatorState.RELOADING,
        }

    @property
    def is_terminal(self) -> bool:
        """Return True when the latest refresh attempt reached a terminal state."""
        return self.state in {
            CoordinatorState.SUCCEEDED,
            CoordinatorState.FAILED,
            CoordinatorState.RECOVERY_REQUIRED,
        }
