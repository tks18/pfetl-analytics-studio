"""Server-owned delegated Core execution coordinator and operation admission gate.

Owns
----
- Single server-lifetime state machine coordinating preflight, child execution, log
  capture, publication verification, cache invalidation, and UI reload signaling.
- Operation admission gate and active-lease drain counter preventing concurrent data
  access while delegated writes execute.
- Exact-profile independent desktop GUI launching for standalone sessions.

Does not own
------------
- NiceGUI widgets or dialogs (owned by `ui/core_integration.py`).
- Core financial algorithms, configuration editing, or database schema mutation.
"""

from __future__ import annotations

import contextlib
import os
import subprocess
import sys
import threading
import time
import uuid
from collections.abc import Callable, Generator
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import IO

from pfetl_analytics_studio.context import AppSessionManager
from pfetl_analytics_studio.core_integration.models import (
    CapabilityStatus,
    CoordinatorSnapshot,
    CoordinatorState,
    CoreOwnershipMode,
    CoreSelection,
    LaunchKind,
    ResolutionMode,
    TerminalOutcome,
    parse_semantic_version,
)
from pfetl_analytics_studio.core_integration.ownership import ParentCoreHost, RefreshInterlock
from pfetl_analytics_studio.core_integration.preflight import (
    PreflightBaseline,
    compute_file_sha256,
    run_refresh_preflight,
    verify_local_naive_run_window,
)
from pfetl_analytics_studio.core_integration.process import (
    BoundedLogBuffer,
    build_sanitized_child_env,
    build_subprocess_creation_flags,
    can_break_away_from_current_job,
    focus_process_main_window,
)
from pfetl_analytics_studio.core_integration.progress import PhaseProgressTracker
from pfetl_analytics_studio.core_integration.resolver import (
    build_parent_core_command,
    probe_command_capabilities,
    probe_command_version,
    verify_command_identity_unchanged,
)
from pfetl_analytics_studio.data import (
    ControlPlaneReader,
    DuckDBReader,
    PFETLCatalog,
    PublicationStatus,
    data_access_gate_bypass,
    evaluate_profile_drift,
    probe_pipeline_lock,
    verify_publication_consistency,
)
from pfetl_analytics_studio.profile import PFETLProfile, ProfileDriftStatus

_DEFAULT_DRAIN_TIMEOUT_SECONDS = 10.0
_LOCK_RELEASE_WAIT_SECONDS = 5.0
_LOCK_RELEASE_POLL_SECONDS = 0.2


@dataclass(frozen=True)
class ActionResult:
    """Typed immediate outcome for coordinator admission or GUI launch requests."""

    accepted: bool
    message: str = ""


class OperationLeaseGate:
    """Thread-safe admission gate tracking active read/export leases for safe draining."""

    def __init__(self) -> None:
        """Initialize an open gate with zero active operations."""
        self._cond = threading.Condition()
        self._closed = False
        self._active_leases = 0

    def close(self) -> None:
        """Close admission immediately so no new ordinary operations can start."""
        with self._cond:
            self._closed = True
            self._cond.notify_all()

    def open(self) -> None:
        """Reopen admission for ordinary Studio operations."""
        with self._cond:
            self._closed = False
            self._cond.notify_all()

    def is_closed(self) -> bool:
        """Return True when ordinary operations are currently blocked."""
        with self._cond:
            return self._closed

    def acquire(self) -> bool:
        """Enter an operation lease if admission is open; return False if gated."""
        with self._cond:
            if self._closed:
                return False
            self._active_leases += 1
            return True

    def release(self) -> None:
        """Exit a previously acquired operation lease and wake waiting drainers."""
        with self._cond:
            if self._active_leases > 0:
                self._active_leases -= 1
            if self._active_leases == 0:
                self._cond.notify_all()

    def wait_drained(self, timeout_seconds: float) -> bool:
        """Wait until all previously admitted leases exit, up to `timeout_seconds`."""
        deadline = time.monotonic() + max(0.1, timeout_seconds)
        with self._cond:
            while self._active_leases > 0:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return False
                self._cond.wait(timeout=remaining)
            return True


def _is_remote_dev_mode() -> bool:
    """Return True when non-loopback dev override disables local execution."""
    return os.environ.get("PFETL_STUDIO_DEV_ALLOW_REMOTE", "").strip().lower() in (
        "1",
        "true",
        "yes",
    )


def _wait_for_pipeline_lock_release(lock_path: Path, timeout_seconds: float) -> bool:
    """Poll non-mutatingly until Core's OS pipeline lock is released or timeout expires."""
    deadline = time.monotonic() + max(0.1, timeout_seconds)
    while time.monotonic() < deadline:
        if not probe_pipeline_lock(lock_path):
            return True
        time.sleep(_LOCK_RELEASE_POLL_SECONDS)
    return not probe_pipeline_lock(lock_path)


class CoreRefreshCoordinator:  # pylint: disable=too-many-instance-attributes
    """Server-lifetime coordinator for delegated Core pipeline runs and desktop launches."""

    def __init__(
        self,
        session: AppSessionManager,
        *,
        owner_mode: CoreOwnershipMode = CoreOwnershipMode.STANDALONE,
        parent_host: ParentCoreHost | None = None,
        runtime_file: Path | None = None,
        reload_mode: bool = False,
        drain_timeout_seconds: float = _DEFAULT_DRAIN_TIMEOUT_SECONDS,
        on_terminal_callback: Callable[[CoordinatorSnapshot], None] | None = None,
    ) -> None:
        """Initialize coordinator bound to the server's `AppSessionManager`."""
        self._session = session
        self._owner_mode = owner_mode
        self._parent_host = parent_host if owner_mode == CoreOwnershipMode.CORE_MANAGED else None
        self._parent_selection: CoreSelection | None = None
        self._parent_error: str = ""
        self._runtime_file = runtime_file
        self._reload_mode = reload_mode
        self._drain_timeout_seconds = drain_timeout_seconds
        self._on_terminal_callback = on_terminal_callback

        self._lock = threading.RLock()
        self.gate = OperationLeaseGate()
        self._logs = BoundedLogBuffer()
        self._progress = PhaseProgressTracker()
        self._interlock = RefreshInterlock(runtime_file) if runtime_file is not None else None

        self._state: CoordinatorState = CoordinatorState.IDLE
        self._attempt_id: str | None = None
        self._profile_id: str | None = None
        self._profile_label: str = ""
        self._started_at_utc: datetime | None = None
        self._monotonic_start: float = 0.0
        self._stage_label: str = "Idle"
        self._exit_code: int | None = None
        self._outcome: TerminalOutcome | None = None
        self._headline: str = ""
        self._detail: str = ""
        self._remediation: str = ""
        self._verified_run_id: str | None = None
        self._warning_note: str = ""
        self._outcome_dismissed: bool = False
        self._generation: int = 0
        self._worker_thread: threading.Thread | None = None

    @property
    def owner_mode(self) -> CoreOwnershipMode:
        """Return detected lifecycle ownership mode for this Studio server."""
        return self._owner_mode

    @property
    def parent_host(self) -> ParentCoreHost | None:
        """Return launching Core host metadata when hosted by Core."""
        return self._parent_host

    @property
    def is_parent_pinned(self) -> bool:
        """Return True when refreshes are locked to the launching Core executable."""
        return self._owner_mode == CoreOwnershipMode.CORE_MANAGED and self._parent_host is not None

    @property
    def can_focus_parent_window(self) -> bool:
        """Return True when Studio can bring the launching Core window to front."""
        return (
            sys.platform == "win32"
            and self.is_parent_pinned
            and self._parent_host is not None
            and self._parent_host.pid is not None
        )

    @property
    def parent_validation_error(self) -> str:
        """Return latest validation error for the pinned parent Core executable, if any."""
        with self._lock:
            return self._parent_error

    def resolve_effective_selection(
        self,
        saved_selection: CoreSelection | None,
    ) -> CoreSelection | None:
        """Return the active selection, preferring the pinned parent host when hosted."""
        if self.is_parent_pinned:
            with self._lock:
                return self._parent_selection
        return saved_selection

    def ensure_parent_selection_validated(self) -> CoreSelection | None:
        """Lazily probe and cache the launching Core executable for Core-managed sessions."""
        if not self.is_parent_pinned or self._parent_host is None:
            return None
        with self._lock:
            cached = self._parent_selection
        if cached is not None:
            id_ok, _ = verify_command_identity_unchanged(cached.command)
            if id_ok:
                return cached

        cmd = build_parent_core_command(self._parent_host)
        if cmd is None:
            with self._lock:
                self._parent_selection = None
                self._parent_error = f"Launching Core executable is unavailable: '{self._parent_host.executable_path}'."
            return None

        capability = probe_command_capabilities(cmd)
        if capability.status != CapabilityStatus.SUPPORTED or not capability.can_run:
            with self._lock:
                self._parent_selection = None
                self._parent_error = (
                    capability.reason or "Launching Core executable failed validation."
                )
            return None

        selection = CoreSelection(
            mode=ResolutionMode.AUTOMATIC,
            command=cmd,
            capability=capability,
            confirmed_at=datetime.now(UTC),
        )
        with self._lock:
            self._parent_selection = selection
            self._parent_error = ""
        return selection

    def focus_parent_core(self) -> ActionResult:
        """Bring the running parent PFETL Core window to the foreground on Windows."""
        if not self.is_parent_pinned or self._parent_host is None or self._parent_host.pid is None:
            return ActionResult(
                accepted=False,
                message="Parent PFETL Core window handle is unavailable in this session.",
            )
        ok, message = focus_process_main_window(self._parent_host.pid)
        return ActionResult(accepted=ok, message=message)

    @property
    def is_busy(self) -> bool:
        """Return True while ordinary Studio operations must be blocked."""
        with self._lock:
            return self._state in {
                CoordinatorState.PREPARING,
                CoordinatorState.RUNNING,
                CoordinatorState.VERIFYING,
                CoordinatorState.RELOADING,
            }

    @property
    def generation(self) -> int:
        """Return monotonically advancing execution generation token."""
        with self._lock:
            return self._generation

    def get_run_disabled_reason(
        self,
        profile: PFETLProfile | None,
        selection: CoreSelection | None,
    ) -> str | None:
        """Return a concise explanation when Run Pipeline is unavailable, else None."""
        if self.is_busy:
            return "A delegated pipeline refresh is already running."
        if self._reload_mode:
            return "Pipeline execution is disabled while the server runs in auto-reload mode."
        if _is_remote_dev_mode():
            return "Pipeline execution is disabled in non-loopback remote dev mode."
        if self._owner_mode == CoreOwnershipMode.UNKNOWN_MANAGED:
            return (
                "This Studio server is managed by an unmarked legacy host. "
                "Upgrade the host or launch Studio standalone to run pipelines."
            )
        if profile is None:
            return "Connect a Settings and FinancialRules profile first."
        effective_selection = self.resolve_effective_selection(selection)
        if self.is_parent_pinned and effective_selection is None:
            with self._lock:
                err = self._parent_error
            return err or "Validating launching PFETL Core host executable…"
        if effective_selection is None:
            return "Select and confirm a PFETL Core installation first."
        if (
            effective_selection.capability.status != CapabilityStatus.SUPPORTED
            or not effective_selection.capability.can_run
        ):
            return (
                effective_selection.capability.reason
                or "Selected Core executable cannot run unattended."
            )
        return None

    def get_open_core_disabled_reason(
        self,
        profile: PFETLProfile | None,
        selection: CoreSelection | None,
    ) -> str | None:
        """Return a concise explanation when Open Core desktop launch is unavailable."""
        if self.is_busy:
            return "Unavailable while a delegated pipeline refresh is running."
        if self._owner_mode == CoreOwnershipMode.CORE_MANAGED:
            return "This Studio session is hosted by an already-open PFETL Core window."
        if profile is None:
            return "Connect a Settings and FinancialRules profile first."
        if selection is None:
            return "Select and confirm a PFETL Core installation first."
        if not selection.capability.can_open_exact_gui:
            return (
                "Selected Core executable does not support exact-profile desktop launch "
                "(gui --config --rules)."
            )
        return None

    def snapshot(self) -> CoordinatorSnapshot:
        """Build an immutable UI-facing status snapshot."""
        with self._lock:
            log_lines, _ = self._logs.snapshot()
            progress_snap = self._progress.snapshot()
            elapsed = (
                max(0.0, time.monotonic() - self._monotonic_start)
                if self._monotonic_start > 0.0
                and self._state
                in {
                    CoordinatorState.PREPARING,
                    CoordinatorState.RUNNING,
                    CoordinatorState.VERIFYING,
                    CoordinatorState.RELOADING,
                }
                else self._last_elapsed()
            )
            return CoordinatorSnapshot(
                state=self._state,
                owner_mode=self._owner_mode,
                attempt_id=self._attempt_id,
                profile_id=self._profile_id,
                profile_label=self._profile_label,
                started_at_utc=self._started_at_utc,
                elapsed_seconds=elapsed,
                stage_label=self._stage_label,
                log_lines=log_lines,
                structured_logs=progress_snap.structured_logs,
                log_cursor=progress_snap.log_cursor,
                current_phase=progress_snap.current_phase,
                current_phase_pct=progress_snap.current_pct,
                completed_phases=progress_snap.completed_phases,
                warning_count=progress_snap.warning_count,
                error_count=progress_snap.error_count,
                exit_code=self._exit_code,
                outcome=self._outcome,
                headline=self._headline,
                detail=self._detail,
                remediation=self._remediation,
                verified_run_id=self._verified_run_id,
                warning_note=self._warning_note,
                outcome_dismissed=self._outcome_dismissed,
            )

    def _last_elapsed(self) -> float:
        if self._monotonic_start <= 0.0 or self._started_at_utc is None:
            return 0.0
        return max(0.0, (datetime.now(UTC) - self._started_at_utc).total_seconds())

    def dismiss_outcome(self) -> None:
        """Hide the terminal outcome banner after user acknowledgement."""
        with self._lock:
            if not self.is_busy:
                self._outcome_dismissed = True

    @contextlib.contextmanager
    def operation_lease(self) -> Generator[bool]:
        """Acquire an ordinary read/diagnostic operation lease for the duration of a call.

        Yields `True` when admitted (and releases in `finally`), or `False` when refresh
        admission has already closed.
        """
        acquired = self.gate.acquire()
        if not acquired:
            yield False
            return
        try:
            yield True
        finally:
            self.gate.release()

    def start_refresh(
        self,
        profile: PFETLProfile | None,
        selection: CoreSelection | None,
    ) -> ActionResult:
        """Atomically reserve execution, close admission, and spawn the refresh worker."""
        with self._lock:
            authoritative = self._session.context.profile
            if authoritative is None:
                return ActionResult(
                    accepted=False,
                    message="Connect a Settings and FinancialRules profile first.",
                )
            if profile is not None and profile.profile_id != authoritative.profile_id:
                return ActionResult(
                    accepted=False,
                    message=(
                        "Active profile changed while the dialog was open. "
                        "Close and reopen Pipeline Control to refresh the current profile."
                    ),
                )

            effective_selection = self.resolve_effective_selection(selection)
            reason = self.get_run_disabled_reason(authoritative, effective_selection)
            if reason is not None:
                return ActionResult(accepted=False, message=reason)
            assert effective_selection is not None

            if self._interlock is not None:
                acquired, interlock_reason = self._interlock.try_acquire()
                if not acquired:
                    return ActionResult(
                        accepted=False,
                        message=(
                            interlock_reason or "Host is currently stopping or restarting Studio."
                        ),
                    )

            self.gate.close()
            self._generation += 1
            gen = self._generation
            self._attempt_id = f"refresh-{uuid.uuid4().hex[:10]}"
            self._profile_id = authoritative.profile_id
            self._profile_label = authoritative.label
            self._started_at_utc = datetime.now(UTC)
            self._monotonic_start = time.monotonic()
            self._state = CoordinatorState.PREPARING
            self._stage_label = "Draining active reads & validating profile…"
            self._exit_code = None
            self._outcome = None
            self._headline = ""
            self._detail = ""
            self._remediation = ""
            self._verified_run_id = None
            self._warning_note = ""
            self._outcome_dismissed = False
            self._logs.clear()
            self._progress.reset()

            worker = threading.Thread(
                target=self._run_worker,
                args=(gen, authoritative, effective_selection, self._monotonic_start),
                name=f"pfetl-core-{self._attempt_id}",
                daemon=True,
            )
            self._worker_thread = worker
            worker.start()
            return ActionResult(accepted=True, message="Pipeline refresh started.")

    def wait_for_idle(self, timeout_seconds: float = 30.0) -> bool:
        """Wait for the active background worker thread to finish (primarily for tests)."""
        with self._lock:
            worker = self._worker_thread
        if worker is None:
            return True
        worker.join(timeout=max(0.1, timeout_seconds))
        return not worker.is_alive()

    def _finish(
        self,
        *,
        state: CoordinatorState,
        outcome: TerminalOutcome,
        stage_label: str,
        headline: str,
        detail: str,
        remediation: str = "",
        verified_run_id: str | None = None,
        warning_note: str = "",
        exit_code: int | None = None,
        reopen_gate: bool = True,
    ) -> None:
        """Atomically complete cleanup and publish terminal state under the coordinator lock."""
        with self._lock:
            if reopen_gate:
                self.gate.open()
            if self._interlock is not None:
                self._interlock.release()
            self._worker_thread = None
            self._state = state
            self._outcome = outcome
            self._stage_label = stage_label
            self._headline = headline
            self._detail = detail
            self._remediation = remediation
            self._verified_run_id = verified_run_id
            self._warning_note = warning_note
            if exit_code is not None:
                self._exit_code = exit_code
            self._outcome_dismissed = False

        if self._on_terminal_callback is not None:
            try:
                self._on_terminal_callback(self.snapshot())
            except Exception:  # noqa: BLE001
                pass

    def _run_worker(
        self,
        generation: int,
        profile: PFETLProfile,
        selection: CoreSelection,
        monotonic_start: float,
    ) -> None:
        """Execute full drain -> preflight -> spawn -> verify -> reload lifecycle off loop."""
        try:
            if not self.gate.wait_drained(self._drain_timeout_seconds):
                self._finish(
                    state=CoordinatorState.FAILED,
                    outcome=TerminalOutcome.FAILED_PREFLIGHT,
                    stage_label="Preflight aborted",
                    headline="Timed out waiting for active Studio reads to finish",
                    detail=(
                        "An ongoing query or export did not finish before the drain limit. "
                        "PFETL Core was not started."
                    ),
                    remediation="Wait for exports to finish and retry Run Pipeline.",
                )
                return

            id_ok, id_err = verify_command_identity_unchanged(selection.command)
            if not id_ok:
                self._finish(
                    state=CoordinatorState.FAILED,
                    outcome=TerminalOutcome.FAILED_PREFLIGHT,
                    stage_label="Executable validation failed",
                    headline="Selected Core executable changed or is unavailable",
                    detail=id_err,
                    remediation="Open Core Setup to revalidate and confirm the installation.",
                )
                return

            live_cap = selection.capability
            live_ver, _, ver_err = probe_command_version(selection.command)
            if ver_err or live_ver is None:
                self._finish(
                    state=CoordinatorState.FAILED,
                    outcome=TerminalOutcome.FAILED_PREFLIGHT,
                    stage_label="Executable validation failed",
                    headline="Selected Core executable failed version verification",
                    detail=ver_err or "Unable to verify Core version before launch.",
                    remediation="Open Core Setup to revalidate and confirm the installation.",
                )
                return
            if live_cap.version is None or live_ver != live_cap.version:
                self._finish(
                    state=CoordinatorState.FAILED,
                    outcome=TerminalOutcome.FAILED_PREFLIGHT,
                    stage_label="Executable validation failed",
                    headline="Installed Core version changed since last validation",
                    detail=(
                        f"Validated Core version was {live_cap.version or 'unknown'}, "
                        f"but live executable reported {live_ver}."
                    ),
                    remediation="Open Core Setup to revalidate and confirm the installation.",
                )
                return

            if live_cap.status != CapabilityStatus.SUPPORTED or not live_cap.can_run:
                self._finish(
                    state=CoordinatorState.FAILED,
                    outcome=TerminalOutcome.FAILED_PREFLIGHT,
                    stage_label="Executable validation failed",
                    headline="Selected Core executable failed pre-run validation",
                    detail=live_cap.reason or "Unsupported Core installation.",
                    remediation="Open Core Setup to select a compatible installation.",
                )
                return

            with data_access_gate_bypass():
                preflight = run_refresh_preflight(
                    profile,
                    executable_version=live_cap.version,
                    monotonic_start=monotonic_start,
                )

            if not preflight.ok or preflight.baseline is None:
                self._finish(
                    state=CoordinatorState.FAILED,
                    outcome=TerminalOutcome.FAILED_PREFLIGHT,
                    stage_label="Preflight failed",
                    headline="Pipeline refresh blocked before launch",
                    detail=preflight.reason,
                    remediation=preflight.remediation,
                )
                return

            baseline = preflight.baseline
            self._execute_and_verify(generation, profile, selection, baseline)
        except Exception as exc:  # noqa: BLE001
            self._finish(
                state=CoordinatorState.FAILED,
                outcome=TerminalOutcome.FAILED_PREFLIGHT,
                stage_label="Unexpected error",
                headline="Delegated refresh aborted unexpectedly",
                detail=str(exc),
                remediation="Inspect Operations diagnostics or run PFETL Core manually.",
            )

    def _execute_and_verify(
        self,
        generation: int,
        profile: PFETLProfile,
        selection: CoreSelection,
        baseline: PreflightBaseline,
    ) -> None:
        """Spawn the validated Core CLI, stream sanitized output, and verify publication."""
        with self._lock:
            if self._generation != generation:
                return
            self._state = CoordinatorState.RUNNING
            self._stage_label = f"Running PFETL Core {baseline.executable_version.format()}…"

        cmd = [
            *selection.command.argv_prefix,
            "run",
            "--config",
            str(baseline.settings_path),
            "--rules",
            str(baseline.rules_path),
            "--cron",
        ]
        popen_kwargs: dict[str, object] = {
            "cwd": str(baseline.child_cwd),
            "env": build_sanitized_child_env(),
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.PIPE,
            "stderr": subprocess.PIPE,
            "shell": False,
        }
        if sys.platform == "win32":
            popen_kwargs["creationflags"] = build_subprocess_creation_flags(LaunchKind.RUN)

        spawn_local_naive = datetime.now()
        try:
            proc = subprocess.Popen(cmd, **popen_kwargs)  # type: ignore[call-overload]  # pylint: disable=consider-using-with
        except OSError as exc:
            self._finish(
                state=CoordinatorState.FAILED,
                outcome=TerminalOutcome.FAILED_PREFLIGHT,
                stage_label="Launch failed",
                headline="Failed to launch PFETL Core process",
                detail=str(exc),
                remediation="Verify the executable path and permissions in Core Setup.",
            )
            return

        reader_threads = self._start_pipe_readers(proc)
        exit_code = proc.wait()
        for thread in reader_threads:
            thread.join(timeout=2.0)
        for pipe in (proc.stdout, proc.stderr):
            if pipe is not None:
                try:
                    pipe.close()
                except OSError:
                    pass
        exit_local_naive = datetime.now()

        with self._lock:
            self._exit_code = exit_code
            self._state = CoordinatorState.VERIFYING
            self._stage_label = "Verifying committed warehouse publication…"

        self._verify_and_reload(
            profile=profile,
            baseline=baseline,
            exit_code=exit_code,
            spawn_local_naive=spawn_local_naive,
            exit_local_naive=exit_local_naive,
        )

    def _start_pipe_readers(self, proc: subprocess.Popen[bytes]) -> list[threading.Thread]:
        """Spawn daemon threads draining stdout and stderr pipes incrementally."""
        threads: list[threading.Thread] = []

        def _drain(pipe: IO[bytes] | None) -> None:
            if pipe is None:
                return
            read1_fn = getattr(pipe, "read1", None)
            pending = b""
            try:
                while True:
                    chunk = read1_fn(4096) if callable(read1_fn) else pipe.read(1024)
                    if not isinstance(chunk, bytes) or not chunk:
                        break
                    pending += chunk
                    while b"\n" in pending or b"\r" in pending:
                        idx_n = pending.find(b"\n")
                        idx_r = pending.find(b"\r")
                        if idx_n == -1:
                            split_idx = idx_r
                        elif idx_r == -1:
                            split_idx = idx_n
                        else:
                            split_idx = min(idx_n, idx_r)
                        raw_line = pending[:split_idx]
                        pending = pending[split_idx + 1 :]
                        if raw_line:
                            decoded_line = raw_line.decode("utf-8", errors="replace")
                            narrative = self._progress.ingest_raw(decoded_line)
                            if narrative is not None:
                                self._logs.append_raw(narrative)
                if pending:
                    narrative = self._progress.ingest_raw(pending.decode("utf-8", errors="replace"))
                    if narrative is not None:
                        self._logs.append_raw(narrative)
            except (OSError, ValueError):
                pass

        for idx, pipe in enumerate((proc.stdout, proc.stderr)):
            thread = threading.Thread(
                target=_drain,
                args=(pipe,),
                name=f"pfetl-core-stream-{idx}",
                daemon=True,
            )
            thread.start()
            threads.append(thread)
        return threads

    def _verify_and_reload(
        self,
        *,
        profile: PFETLProfile,
        baseline: PreflightBaseline,
        exit_code: int,
        spawn_local_naive: datetime,
        exit_local_naive: datetime,
    ) -> None:
        """Verify lock release, publication identity, timestamps, producer, and config."""
        if not _wait_for_pipeline_lock_release(profile.lock_path, _LOCK_RELEASE_WAIT_SECONDS):
            self._finish(
                state=CoordinatorState.RECOVERY_REQUIRED,
                outcome=TerminalOutcome.RECOVERY_REQUIRED,
                stage_label="Lock still active",
                headline="Warehouse recovery check required",
                detail="PFETL Core exited, but pipeline.lock is still held.",
                remediation="Inspect running processes and recover in PFETL Core.",
                exit_code=exit_code,
                reopen_gate=True,
            )
            return

        with data_access_gate_bypass():
            duck_reader = DuckDBReader(profile)
            cp_reader = ControlPlaneReader(profile)
            pub = verify_publication_consistency(duck_reader, cp_reader)
            catalog = PFETLCatalog(profile)
            new_prov = (
                catalog.get_run_provenance(pub.duckdb_latest_run_id)
                if pub.duckdb_latest_run_id
                else None
            )
            _, compat_report = catalog.discover()

        if pub.status != PublicationStatus.VERIFIED or not pub.duckdb_latest_run_id:
            self._finish(
                state=CoordinatorState.RECOVERY_REQUIRED,
                outcome=TerminalOutcome.RECOVERY_REQUIRED,
                stage_label="Publication verification failed",
                headline="Warehouse recovery required after pipeline run",
                detail=pub.reason or f"Publication status is {pub.status.value}.",
                remediation=pub.remediation or "Inspect Operations and recover in PFETL Core.",
                exit_code=exit_code,
                reopen_gate=True,
            )
            return

        new_run_id = pub.duckdb_latest_run_id
        if new_run_id == baseline.baseline_run_id:
            detail_msg = (
                f"PFETL Core exited with code {exit_code}, and the previous verified run "
                f"({baseline.baseline_run_id[:8]}) remains active unchanged."
            )
            if exit_code == 0:
                detail_msg = (
                    "PFETL Core exited with code 0, but no new committed publication was "
                    f"recorded. Previous verified run ({baseline.baseline_run_id[:8]}) remains active."
                )
            self._finish(
                state=CoordinatorState.FAILED,
                outcome=TerminalOutcome.FAILED_UNCHANGED,
                stage_label="No new publication",
                headline="Pipeline did not produce a new publication",
                detail=detail_msg,
                remediation="Review live output above or inspect Operations logs.",
                verified_run_id=baseline.baseline_run_id,
                exit_code=exit_code,
                reopen_gate=True,
            )
            return

        if new_prov is None:
            self._finish(
                state=CoordinatorState.RECOVERY_REQUIRED,
                outcome=TerminalOutcome.RECOVERY_REQUIRED,
                stage_label="Provenance missing",
                headline="New publication lacks Control Plane provenance",
                detail=f"Run '{new_run_id}' could not be loaded from Control Plane.",
                remediation="Inspect Operations and verify the database pair in PFETL Core.",
                exit_code=exit_code,
                reopen_gate=True,
            )
            return

        ts_ok, ts_err = verify_local_naive_run_window(
            started_at=new_prov.started_at,
            finished_at=new_prov.finished_at,
            spawn_local_naive=spawn_local_naive,
            exit_local_naive=exit_local_naive,
        )
        if not ts_ok:
            self._finish(
                state=CoordinatorState.RECOVERY_REQUIRED,
                outcome=TerminalOutcome.RECOVERY_REQUIRED,
                stage_label="Run attribution failed",
                headline="Run timestamp fell outside execution window",
                detail=ts_err,
                remediation="Reload Published Data after confirming no external Core runs occurred.",
                exit_code=exit_code,
                reopen_gate=True,
            )
            return

        producer_ver = parse_semantic_version(new_prov.application_version)
        if producer_ver is None or producer_ver != baseline.executable_version:
            self._finish(
                state=CoordinatorState.RECOVERY_REQUIRED,
                outcome=TerminalOutcome.RECOVERY_REQUIRED,
                stage_label="Producer mismatch",
                headline="Published producer version does not match selected Core",
                detail=(
                    f"Expected Core {baseline.executable_version.format()}, "
                    f"but publication recorded '{new_prov.application_version or 'UNKNOWN'}'."
                ),
                remediation="Confirm executable selection and check for concurrent external runs.",
                exit_code=exit_code,
                reopen_gate=True,
            )
            return

        warning_parts: list[str] = []
        if not new_prov.is_complete:
            self._finish(
                state=CoordinatorState.RECOVERY_REQUIRED,
                outcome=TerminalOutcome.RECOVERY_REQUIRED,
                stage_label="Snapshot missing",
                headline="New publication is missing configuration snapshots",
                detail="Control Plane did not record complete Settings/Rules snapshots for the run.",
                remediation="Inspect Operations and republish cleanly in PFETL Core.",
                exit_code=exit_code,
                reopen_gate=True,
            )
            return

        drift = evaluate_profile_drift(profile, new_prov)
        if drift.status == ProfileDriftStatus.DRIFTED:
            warning_parts.append(
                "Configuration drift detected between saved profile TOMLs and committed run snapshot."
            )

        try:
            post_settings_sha = compute_file_sha256(baseline.settings_path)
            post_rules_sha = compute_file_sha256(baseline.rules_path)
            if (
                post_settings_sha != baseline.settings_sha256
                or post_rules_sha != baseline.rules_sha256
            ):
                warning_parts.append(
                    "Profile TOML files were modified while the pipeline was running; "
                    "re-run to apply the latest edits."
                )
        except OSError:
            warning_parts.append("Unable to re-hash profile TOML files after completion.")

        if not compat_report.is_compatible:
            compat_detail = "; ".join(compat_report.diagnostics[:3]) or (
                f"Catalog compatibility status is {compat_report.status.value}."
            )
            self._finish(
                state=CoordinatorState.RECOVERY_REQUIRED,
                outcome=TerminalOutcome.RECOVERY_REQUIRED,
                stage_label="Schema compatibility failed",
                headline="New publication is incompatible with Studio",
                detail=compat_detail,
                remediation=(
                    "Inspect Operations diagnostics and upgrade Studio or recover the "
                    "warehouse in PFETL Core before resuming analytics."
                ),
                exit_code=exit_code,
                reopen_gate=True,
            )
            return

        with self._lock:
            self._state = CoordinatorState.RELOADING
            self._stage_label = "Invalidating cache & reloading workspace…"

        try:
            with data_access_gate_bypass():
                hydrated_ctx = self._session.complete_delegated_refresh()
        except Exception as exc:  # noqa: BLE001
            self._finish(
                state=CoordinatorState.RECOVERY_REQUIRED,
                outcome=TerminalOutcome.RECOVERY_REQUIRED,
                stage_label="Context reload failed",
                headline="Failed to reload workspace after publication commit",
                detail=str(exc),
                remediation="Inspect Operations diagnostics or reload the profile manually.",
                exit_code=exit_code,
                reopen_gate=True,
            )
            return

        if (
            hydrated_ctx.profile_id != baseline.profile_id
            or hydrated_ctx.analytical_run_id != new_run_id
            or hydrated_ctx.compatibility is None
            or not hydrated_ctx.compatibility.is_compatible
        ):
            self._finish(
                state=CoordinatorState.RECOVERY_REQUIRED,
                outcome=TerminalOutcome.RECOVERY_REQUIRED,
                stage_label="Reload verification failed",
                headline="Hydrated workspace did not match the verified publication",
                detail=(
                    f"Expected profile '{baseline.profile_id}' / run '{new_run_id[:8]}', "
                    f"loaded profile '{hydrated_ctx.profile_id or 'none'}' / "
                    f"run '{(hydrated_ctx.analytical_run_id or 'none')[:8]}'."
                ),
                remediation="Reload Published Data or inspect Operations diagnostics.",
                exit_code=exit_code,
                reopen_gate=True,
            )
            return

        warning_note = " ".join(warning_parts)
        if exit_code != 0:
            self._finish(
                state=CoordinatorState.SUCCEEDED,
                outcome=TerminalOutcome.COMMITTED_WITH_WARNING,
                stage_label="Committed with execution warning",
                headline=f"Committed with execution warning (run {new_run_id[:8]})",
                detail=(
                    f"A new verified publication ({new_run_id[:8]}) was committed and loaded, "
                    f"but PFETL Core exited with status code {exit_code}."
                ),
                remediation="Review live output above or inspect Operations logs.",
                verified_run_id=new_run_id,
                warning_note=warning_note,
                exit_code=exit_code,
                reopen_gate=True,
            )
            return

        self._finish(
            state=CoordinatorState.SUCCEEDED,
            outcome=TerminalOutcome.SUCCEEDED,
            stage_label="Refresh complete",
            headline=f"Workspace refreshed with run {new_run_id[:8]}",
            detail=f"Verified publication from Core {producer_ver.format()} loaded automatically.",
            verified_run_id=new_run_id,
            warning_note=warning_note,
            exit_code=0,
            reopen_gate=True,
        )

    def open_core_desktop(
        self,
        profile: PFETLProfile | None,
        selection: CoreSelection | None,
    ) -> ActionResult:
        """Launch PFETL Core desktop GUI bound to the exact active profile pair."""
        reason = self.get_open_core_disabled_reason(profile, selection)
        if reason is not None:
            return ActionResult(accepted=False, message=reason)
        assert profile is not None and selection is not None

        id_ok, id_err = verify_command_identity_unchanged(selection.command)
        if not id_ok:
            return ActionResult(accepted=False, message=id_err)

        allow_breakaway = can_break_away_from_current_job()
        cmd = [
            *selection.command.argv_prefix,
            "gui",
            "--config",
            str(profile.settings_path.resolve()),
            "--rules",
            str(profile.rules_path.resolve()),
        ]
        popen_kwargs: dict[str, object] = {
            "cwd": str(profile.settings_path.resolve().parent),
            "env": build_sanitized_child_env(),
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "shell": False,
        }
        if sys.platform == "win32":
            popen_kwargs["creationflags"] = build_subprocess_creation_flags(
                LaunchKind.GUI,
                allow_gui_breakaway=allow_breakaway,
            )
        else:
            popen_kwargs["start_new_session"] = True

        try:
            subprocess.Popen(cmd, **popen_kwargs)  # type: ignore[call-overload]  # pylint: disable=consider-using-with
        except OSError as exc:
            return ActionResult(
                accepted=False,
                message=f"Unable to launch PFETL Core desktop GUI: {exc}",
            )
        return ActionResult(
            accepted=True,
            message="PFETL Core desktop launched with the active profile.",
        )
