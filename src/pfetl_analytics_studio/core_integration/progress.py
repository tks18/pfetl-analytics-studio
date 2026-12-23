"""Stateful narrative log parser and multi-phase progress tracker for Core CLI output.

Owns
----
- Classifying sanitized Core CLI narrative lines by semantic severity.
- Extracting percentage updates and phase titles from console progress output.
- Archiving completed phases across intermediate `0% -> 100%` resets so a single
  phase reaching `100%` is never mistaken for overall pipeline completion.

Does not own
------------
- Subprocess execution or pipe draining (owned by `service.py`).
- NiceGUI rendering (owned by `ui/core_integration.py`).
"""

from __future__ import annotations

import re
import threading
from collections import deque
from dataclasses import dataclass
from enum import StrEnum

from pfetl_analytics_studio.core_integration.process import sanitize_log_line

_DEFAULT_MAX_STRUCTURED_LOGS = 200
_LEADING_TS_RE = re.compile(r"^\[(\d{2}:\d{2}:\d{2})\]\s*(.*)$")
_PROGRESS_PCT_RE = re.compile(r"(\d{1,3}(?:\.\d+)?)\s*%")
_PROGRESS_DESC_RE = re.compile(
    r"^(?:[⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏|/\\\-]+\s+)?(.+?)\s+[━─█▓▒░=.\-]+\s+\d{1,3}(?:\.\d+)?%"
)
_STEP_PREFIX = ">>"
_ROLLOVER_HIGH_PCT = 80.0
_ROLLOVER_LOW_PCT = 20.0
_GENERIC_BAR_LABELS: frozenset[str] = frozenset({"etl pipeline progress", "pipeline progress"})

_PHASE_START_RE = re.compile(r"\bPhase\s+(\d+(?:\.\d+)?)(?:/\d+)?\s*:\s*(.+)$", re.IGNORECASE)
_PHASE_COMPLETE_RE = re.compile(r"\bPhase\s+(\d+(?:\.\d+)?)\s+Complete\b", re.IGNORECASE)

_PHASE_START_PCT: dict[str, float] = {
    "1": 5.0,
    "2": 20.0,
    "3": 40.0,
    "3.5": 52.0,
    "4": 60.0,
    "5": 80.0,
}

_PHASE_COMPLETE_PCT: dict[str, float] = {
    "1": 20.0,
    "2": 40.0,
    "3": 60.0,
    "3.5": 60.0,
    "4": 80.0,
    "5": 100.0,
}


class LogSeverity(StrEnum):
    """Semantic severity categories matching Core narrative console markers."""

    STEP = "step"
    PROGRESS = "progress"
    SUCCESS = "success"
    SKIP = "skip"
    WARNING = "warning"
    FAILURE = "failure"
    RECOVERY = "recovery"
    INFO = "info"


@dataclass(frozen=True)
class CompletedPhase:
    """Summary record for a phase that finished or rolled over to a subsequent phase."""

    label: str
    reached_pct: float


@dataclass(frozen=True)
class PipelineProgressSnapshot:
    """Immutable snapshot of active phase progress, completed phases, and counters."""

    current_phase: str
    current_pct: float | None
    completed_phases: tuple[str, ...]
    warning_count: int
    error_count: int
    structured_logs: tuple[tuple[str, str], ...]
    log_cursor: int


def classify_log_severity(line: str) -> LogSeverity:
    """Classify a sanitized narrative line into a semantic severity category."""
    text = line.strip()
    match = _LEADING_TS_RE.match(text)
    body = match.group(2).strip() if match else text

    if body.startswith(_STEP_PREFIX):
        return LogSeverity.STEP
    if body.startswith(("✗", "FAILURE:", "ERROR:")):
        return LogSeverity.FAILURE
    if body.startswith(("!", "WARN:", "WARNING:")):
        return LogSeverity.WARNING
    if body.startswith("♻"):
        return LogSeverity.RECOVERY
    if body.startswith("✓"):
        return LogSeverity.SUCCESS
    if body.startswith("↷"):
        return LogSeverity.SKIP
    if body.startswith("•"):
        return LogSeverity.PROGRESS
    return LogSeverity.INFO


def _extract_step_label(line: str) -> str:
    """Derive a concise phase title from a `>>` narrative step line."""
    text = line.strip()
    match = _LEADING_TS_RE.match(text)
    body = match.group(2).strip() if match else text
    if body.startswith(_STEP_PREFIX):
        body = body[len(_STEP_PREFIX) :].strip()
    # Drop trailing timing/count parentheticals for crisp chip labels.
    body = re.sub(r"\s*\([^)]*\)\s*$", "", body).strip()
    return body[:64] if len(body) > 64 else body


def _is_pure_progress_frame(cleaned: str) -> tuple[bool, str, float | None]:
    """Detect whether a cleaned line represents a console progress bar update."""
    has_bar_glyph = any(ch in cleaned for ch in ("━", "█", "▓", "▒", "░", "╸", "╺"))
    pct_match = _PROGRESS_PCT_RE.search(cleaned)
    if pct_match is None:
        return False, "", None

    try:
        pct_val = max(0.0, min(100.0, float(pct_match.group(1))))
    except ValueError:
        return False, "", None

    if not has_bar_glyph:
        return False, "", None

    desc_match = _PROGRESS_DESC_RE.match(cleaned)
    desc = desc_match.group(1).strip() if desc_match else ""
    return True, desc, pct_val


class PhaseProgressTracker:
    """Thread-safe tracker separating multi-phase progress ticks from narrative logs."""

    def __init__(self, max_logs: int = _DEFAULT_MAX_STRUCTURED_LOGS) -> None:
        """Initialize an empty progress tracker."""
        self._lock = threading.Lock()
        self._max_logs = max(1, max_logs)
        self._logs: deque[tuple[str, str]] = deque(maxlen=self._max_logs)
        self._completed: list[CompletedPhase] = []
        self._current_phase: str = ""
        self._current_pct: float | None = None
        self._warning_count = 0
        self._error_count = 0
        self._cursor = 0

    def reset(self) -> None:
        """Clear all phase history, counters, and buffered narrative entries."""
        with self._lock:
            self._logs.clear()
            self._completed.clear()
            self._current_phase = ""
            self._current_pct = None
            self._warning_count = 0
            self._error_count = 0
            self._cursor = 0

    def _archive_current_phase_locked(self, *, final_pct: float | None = None) -> None:
        """Move the active phase into the completed list if it has a non-empty label."""
        if not self._current_phase:
            return
        pct = final_pct if final_pct is not None else (self._current_pct or 100.0)
        if not self._completed or self._completed[-1].label != self._current_phase:
            self._completed.append(CompletedPhase(label=self._current_phase, reached_pct=pct))
        self._current_phase = ""
        self._current_pct = None

    def ingest_raw(self, raw_line: str) -> str | None:
        """Parse one raw CLI line, returning cleaned narrative text if it should be logged."""
        cleaned = sanitize_log_line(raw_line)
        if not cleaned:
            return None

        is_bar, bar_desc, bar_pct = _is_pure_progress_frame(cleaned)
        with self._lock:
            if is_bar and bar_pct is not None:
                prev_pct = self._current_pct
                if (
                    prev_pct is not None
                    and prev_pct >= _ROLLOVER_HIGH_PCT
                    and bar_pct <= _ROLLOVER_LOW_PCT
                ):
                    self._archive_current_phase_locked(final_pct=prev_pct)
                if bar_desc:
                    is_generic = bar_desc.strip().lower() in _GENERIC_BAR_LABELS
                    if not is_generic:
                        if self._current_phase and self._current_phase != bar_desc:
                            self._archive_current_phase_locked(final_pct=prev_pct or 100.0)
                        self._current_phase = bar_desc
                    elif not self._current_phase:
                        self._current_phase = bar_desc
                self._current_pct = bar_pct
                self._cursor += 1
                return None

            severity = classify_log_severity(cleaned)
            if severity == LogSeverity.WARNING:
                self._warning_count += 1
            elif severity == LogSeverity.FAILURE:
                self._error_count += 1

            phase_done_match = _PHASE_COMPLETE_RE.search(cleaned)
            phase_start_match = _PHASE_START_RE.search(cleaned)
            if phase_done_match is not None:
                phase_key = phase_done_match.group(1)
                done_pct = _PHASE_COMPLETE_PCT.get(phase_key)
                if done_pct is not None:
                    self._current_pct = max(self._current_pct or 0.0, done_pct)
            elif phase_start_match is not None:
                phase_key = phase_start_match.group(1)
                phase_desc = phase_start_match.group(2).strip()
                phase_label = f"Phase {phase_key}: {phase_desc}"
                if len(phase_label) > 72:
                    phase_label = phase_label[:71] + "…"
                if self._current_phase and self._current_phase != phase_label:
                    self._archive_current_phase_locked(final_pct=self._current_pct or 100.0)
                self._current_phase = phase_label
                start_pct = _PHASE_START_PCT.get(phase_key)
                if start_pct is not None:
                    self._current_pct = max(self._current_pct or 0.0, start_pct)
            elif severity == LogSeverity.STEP:
                step_label = _extract_step_label(cleaned)
                if step_label and not self._current_phase:
                    self._current_phase = step_label

            self._logs.append((severity.value, cleaned))
            self._cursor += 1
            return cleaned

    def snapshot(self) -> PipelineProgressSnapshot:
        """Return an immutable snapshot of active phase, history, counters, and logs."""
        with self._lock:
            labels = tuple(
                f"{item.label} ({item.reached_pct:.0f}%)"
                if item.reached_pct < 100.0
                else item.label
                for item in self._completed
            )
            return PipelineProgressSnapshot(
                current_phase=self._current_phase,
                current_pct=self._current_pct,
                completed_phases=labels,
                warning_count=self._warning_count,
                error_count=self._error_count,
                structured_logs=tuple(self._logs),
                log_cursor=self._cursor,
            )
