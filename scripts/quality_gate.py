#!/usr/bin/env python3
# pylint: skip-file
"""Unified Quality Gate & Diagnostics Orchestration Engine.

Repository: pfetl-analytics-studio
Architecture: Two-Tier Automated Quality Verification
- Tier 1 (Fast, ~2s): Ruff Check, Ruff Format Check, Mypy (Staged Pre-Commit)
- Tier 2 (Full, ~40s): Ruff, Format, Mypy, Pyright, Pylint, Pytest (Pre-Push & CI)
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, cast

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts._repo_config import RepoConfig, discover_repo

if sys.platform == "win32":
    reconfig_out = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfig_out):
        reconfig_out(encoding="utf-8", errors="replace")
    reconfig_err = getattr(sys.stderr, "reconfigure", None)
    if callable(reconfig_err):
        reconfig_err(encoding="utf-8", errors="replace")

console = Console()

_REPO_CFG: RepoConfig = discover_repo()
ROOT_DIR = _REPO_CFG.repo_root


@dataclass
class DiagnosticIssue:
    """Normalized diagnostic issue from any static analysis engine."""

    engine: str
    file: str
    line: int
    column: int
    code: str
    severity: str
    message: str


def _empty_issues() -> list[DiagnosticIssue]:
    """Return a typed empty issue list for dataclass default factory."""
    return []


def _empty_metrics() -> dict[str, int | float | str]:
    """Return a typed empty metrics dictionary for dataclass default factory."""
    return {}


@dataclass
class EngineResult:
    """Result summary of a single diagnostic engine run."""

    name: str
    tier: str
    command: list[str]
    duration_seconds: float
    exit_code: int
    passed: bool
    status: str = "PASS"
    issues: list[DiagnosticIssue] = field(default_factory=_empty_issues)
    raw_output: str = ""
    metrics: dict[str, int | float | str] = field(default_factory=_empty_metrics)
    summary: str = ""


def parse_pytest_metrics(output: str) -> tuple[dict[str, int | float | str], str]:
    """Extract dynamic pass/fail/skip/error/total test counts from Pytest output."""
    counts: dict[str, int] = {}
    for key in ("passed", "failed", "skipped", "xfailed", "xpassed", "error", "errors"):
        match = re.search(rf"(\d+)\s+{key}\b", output)
        if match:
            norm_key = "errors" if key in ("error", "errors") else key
            counts[norm_key] = counts.get(norm_key, 0) + int(match.group(1))

    collected_match = re.search(r"collected\s+(\d+)\s+items?", output)
    passed = counts.get("passed", 0)
    failed = counts.get("failed", 0)
    skipped = counts.get("skipped", 0)
    xfailed = counts.get("xfailed", 0)
    errors = counts.get("errors", 0)
    total = (
        int(collected_match.group(1))
        if collected_match
        else (passed + failed + skipped + xfailed + errors)
    )
    metrics: dict[str, int | float | str] = {
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "xfailed": xfailed,
        "errors": errors,
        "total": total,
    }
    summary = f"{passed}/{total} passed" if total else "0 tests collected"
    if failed:
        summary += f", {failed} failed"
    if errors:
        summary += f", {errors} errors"
    if skipped:
        summary += f", {skipped} skipped"
    return metrics, summary


def parse_pylint_metrics(output: str) -> tuple[dict[str, int | float | str], str]:
    """Extract dynamic Pylint ``X.XX/10`` rating from Pylint output."""
    match = re.search(r"rated at\s+(-?\d+(?:\.\d+)?)/10", output)
    if not match:
        return {}, ""
    score = float(match.group(1))
    score_str = f"{score:.2f}/10"
    return {"score": score, "score_label": score_str}, score_str


# -----------------------------------------------------------------------------
# Output Parsers for Normalizing Diagnostic Issues
# -----------------------------------------------------------------------------


def _parse_ruff_output(output: str) -> list[DiagnosticIssue]:
    issues: list[DiagnosticIssue] = []
    # Match: path/file.py:line:col: CODE Message
    pattern = re.compile(r"^([^:]+):(\d+):(\d+):\s+([A-Z0-9]+)\s+(.*)$", re.MULTILINE)
    for match in pattern.finditer(output):
        fpath, line, col, code, msg = match.groups()
        issues.append(
            DiagnosticIssue(
                engine="Ruff",
                file=fpath.strip(),
                line=int(line),
                column=int(col),
                code=code.strip(),
                severity="Error" if code.startswith(("E", "F")) else "Warning",
                message=msg.strip(),
            )
        )
    return issues


def _parse_mypy_output(output: str) -> list[DiagnosticIssue]:
    issues: list[DiagnosticIssue] = []
    # Match: path/file.py:line: error: Message  [code]
    pattern = re.compile(
        r"^([^:]+):(\d+):\s+(error|warning|note):\s+(.*?)(?:\s+\[([a-z-]+)\])?$", re.MULTILINE
    )
    for match in pattern.finditer(output):
        fpath, line, sev, msg, code = match.groups()
        issues.append(
            DiagnosticIssue(
                engine="Mypy",
                file=fpath.strip(),
                line=int(line),
                column=0,
                code=(code or sev).strip(),
                severity=sev.capitalize(),
                message=msg.strip(),
            )
        )
    return issues


def _parse_pyright_output(output: str) -> list[DiagnosticIssue]:
    issues: list[DiagnosticIssue] = []
    # Match: path/file.py:line:col - error: Message (code)
    pattern = re.compile(
        r"^\s*([^:\n]+):(\d+):(\d+)\s+-\s+(error|warning|info):\s+(.*?)(?:\s+\(([a-zA-Z0-9]+)\))?$",
        re.MULTILINE,
    )
    for match in pattern.finditer(output):
        fpath, line, col, sev, msg, code = match.groups()
        issues.append(
            DiagnosticIssue(
                engine="Pyright",
                file=fpath.strip(),
                line=int(line),
                column=int(col),
                code=(code or sev).strip(),
                severity=sev.capitalize(),
                message=msg.strip(),
            )
        )
    return issues


def _parse_pylint_output(output: str) -> list[DiagnosticIssue]:
    issues: list[DiagnosticIssue] = []
    # Match: path/file.py:line:col: C0123: Message (symbol)
    pattern = re.compile(
        r"^([^:]+):(\d+):(\d+):\s+([CRWEF]\d+):\s+(.*?)(?:\s+\(([a-z-]+)\))?$", re.MULTILINE
    )
    for match in pattern.finditer(output):
        fpath, line, col, code, msg, symbol = match.groups()
        sev_map = {"E": "Error", "F": "Fatal", "W": "Warning", "R": "Refactor", "C": "Convention"}
        sev = sev_map.get(code[0], "Warning")
        issues.append(
            DiagnosticIssue(
                engine="Pylint",
                file=fpath.strip(),
                line=int(line),
                column=int(col),
                code=symbol or code,
                severity=sev,
                message=msg.strip(),
            )
        )
    return issues


def _parse_generic_failures(output: str, engine_name: str = "Generic") -> list[DiagnosticIssue]:
    issues: list[DiagnosticIssue] = []
    for line in output.splitlines():
        if "FAILED " in line or "error:" in line.lower():
            issues.append(
                DiagnosticIssue(
                    engine=engine_name,
                    file="general",
                    line=0,
                    column=0,
                    code="FAIL",
                    severity="Error",
                    message=line.strip(),
                )
            )
    return issues


def _parse_json_issues(
    output: str,
    *,
    engine_name: str,
    code_key: str,
    default_code: str,
    message_key: str,
    wrapper_key: str | None = None,
) -> list[DiagnosticIssue]:
    """Parse JSON-formatted auditor output into normalized DiagnosticIssue items."""
    issues: list[DiagnosticIssue] = []
    try:
        raw_obj: object = json.loads(output)
    except json.JSONDecodeError:
        return _parse_generic_failures(output, engine_name=engine_name)

    items_obj: object = raw_obj
    if wrapper_key is not None:
        if not isinstance(raw_obj, dict):
            return issues
        typed_root = cast("dict[object, object]", raw_obj)
        items_obj = typed_root.get(wrapper_key, [])

    if not isinstance(items_obj, list):
        return issues

    for raw_item in cast("list[object]", items_obj):
        if not isinstance(raw_item, dict):
            continue
        item: dict[str, object] = {
            str(k): v for k, v in cast("dict[object, object]", raw_item).items()
        }
        raw_line = item.get("line", 1)
        line_num = raw_line if isinstance(raw_line, int) else 1
        issues.append(
            DiagnosticIssue(
                engine=engine_name,
                file=str(item.get("file", "")),
                line=line_num,
                column=0,
                code=str(item.get(code_key, default_code)),
                severity="Error",
                message=str(item.get(message_key, "")),
            )
        )
    return issues


def _parse_doc_audit_output(output: str) -> list[DiagnosticIssue]:
    return _parse_json_issues(
        output,
        engine_name="Doc Audit",
        code_key="rule",
        default_code="DOC",
        message_key="message",
    )


def _parse_arch_audit_output(output: str) -> list[DiagnosticIssue]:
    return _parse_json_issues(
        output,
        engine_name="Architecture Audit",
        code_key="rule",
        default_code="ARCH",
        message_key="message",
    )


def _parse_typing_debt_output(output: str) -> list[DiagnosticIssue]:
    return _parse_json_issues(
        output,
        engine_name="Typing Debt Audit",
        code_key="debt_kind",
        default_code="DEBT",
        message_key="justification",
        wrapper_key="violations",
    )


# -----------------------------------------------------------------------------
# Engine Execution Runner
# -----------------------------------------------------------------------------


def _run_engine(
    name: str,
    tier: str,
    command: list[str],
    parser_fn: Any,
    *,
    stream_output: bool = False,
) -> EngineResult:
    """Execute a single diagnostic engine command and capture metrics."""
    t0 = time.perf_counter()
    if stream_output:
        captured_lines: list[str] = []
        proc = subprocess.Popen(
            command,
            cwd=ROOT_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            captured_lines.append(line)
            sys.stdout.write(line)
            sys.stdout.flush()
        proc.wait()
        duration = time.perf_counter() - t0
        raw = "".join(captured_lines).strip()
        returncode = proc.returncode
    else:
        proc_res = subprocess.run(
            command,
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        duration = time.perf_counter() - t0
        raw = (proc_res.stdout + "\n" + proc_res.stderr).strip()
        returncode = proc_res.returncode

    passed = returncode == 0
    issues: list[DiagnosticIssue] = []
    if not passed:
        issues = parser_fn(raw) if parser_fn else _parse_generic_failures(raw, engine_name=name)

    metrics: dict[str, int | float | str] = {}
    summary = ""
    if name == "Pytest Suite":
        metrics, summary = parse_pytest_metrics(raw)
    elif name == "Pylint Deep Analysis":
        metrics, summary = parse_pylint_metrics(raw)

    return EngineResult(
        name=name,
        tier=tier,
        command=command,
        duration_seconds=duration,
        exit_code=returncode,
        passed=passed,
        status="PASS" if passed else "FAIL",
        issues=issues,
        raw_output=raw,
        metrics=metrics,
        summary=summary,
    )


# -----------------------------------------------------------------------------
# Orchestrator
# -----------------------------------------------------------------------------


def run_quality_gate(
    tier: str = "full",
    export: str = "cli",
    output_path: str | None = None,
    auto_fix: bool = False,
    quiet: bool = False,
) -> int:
    """Run all configured quality engines based on tier and report results."""
    repo_cfg = discover_repo()
    src_target = repo_cfg.src_scope if repo_cfg.src_scope != "." else "."
    tests_target = (
        str(repo_cfg.tests_dir.relative_to(repo_cfg.repo_root)).replace("\\", "/")
        if repo_cfg.tests_dir is not None
        else "tests/"
    )

    console.print(
        Panel(
            f"[bold cyan]Local-First Quality Gate & Diagnostics[/bold cyan]\n"
            f"[dim]Repository:[/dim] {repo_cfg.repo_name} | [dim]Tier:[/dim] [bold]{tier.upper()}[/bold] | "
            f"[dim]Export:[/dim] [bold]{export.upper()}[/bold]",
            border_style="cyan",
        )
    )

    if auto_fix:
        console.print("[yellow]>> Running auto-fix (Ruff lint & format)...[/yellow]")
        subprocess.run(["uv", "run", "ruff", "check", "--fix", "."], cwd=ROOT_DIR, check=False)
        subprocess.run(["uv", "run", "ruff", "format", src_target], cwd=ROOT_DIR, check=False)

    # Engine Catalog
    engine_specs: list[tuple[str, str, list[str], Any]] = [
        ("Ruff Check", "Fast", ["uv", "run", "ruff", "check", "."], _parse_ruff_output),
        (
            "Ruff Format",
            "Fast",
            ["uv", "run", "ruff", "format", "--check", src_target],
            _parse_generic_failures,
        ),
        ("Mypy Typecheck", "Fast", ["uv", "run", "mypy"], _parse_mypy_output),
    ]
    scripts_dir = repo_cfg.repo_root / "scripts"
    if (scripts_dir / "audit_documentation.py").exists():
        engine_specs.append(
            (
                "Doc Audit",
                "Fast",
                ["uv", "run", "python", "scripts/audit_documentation.py", "--json"],
                _parse_doc_audit_output,
            )
        )
    if (scripts_dir / "audit_architecture.py").exists():
        engine_specs.append(
            (
                "Architecture Audit",
                "Fast",
                ["uv", "run", "python", "scripts/audit_architecture.py", "--json"],
                _parse_arch_audit_output,
            )
        )
    if (
        scripts_dir / "audit_typing_debt.py"
    ).exists() and repo_cfg.typing_baseline_path is not None:
        engine_specs.append(
            (
                "Typing Debt Audit",
                "Fast",
                ["uv", "run", "python", "scripts/audit_typing_debt.py", "--json"],
                _parse_typing_debt_output,
            )
        )

    if tier == "full":
        engine_specs.extend(
            [
                (
                    "Pyright Typecheck",
                    "Full",
                    ["uv", "run", "pyright"],
                    _parse_pyright_output,
                ),
                (
                    "Pylint Deep Analysis",
                    "Full",
                    ["uv", "run", "pylint", src_target],
                    _parse_pylint_output,
                ),
                (
                    "Pytest Suite",
                    "Full",
                    ["uv", "run", "pytest", tests_target, "-v", "-ra", "--durations=15"],
                    _parse_generic_failures,
                ),
            ]
        )
        if repo_cfg.repo_name == "pfetl-analytics-studio":
            engine_specs.extend(
                [
                    (
                        "Visual Regression",
                        "Full",
                        [
                            "uv",
                            "run",
                            "pytest",
                            "tests/presentation/test_design_system.py",
                            "tests/presentation/test_interaction.py",
                            "tests/visualization/test_primitives.py",
                            "-q",
                        ],
                        _parse_generic_failures,
                    ),
                    (
                        "Performance Budget",
                        "Full",
                        [
                            "uv",
                            "run",
                            "pytest",
                            "tests/application/test_query_orchestration.py",
                            "tests/presentation/test_loading_orchestration.py",
                            "-q",
                        ],
                        _parse_generic_failures,
                    ),
                ]
            )

    results: list[EngineResult] = []
    total_start = time.perf_counter()

    for name, eng_tier, cmd, parser_fn in engine_specs:
        stream_this = (name == "Pytest Suite") and (not quiet)
        if not quiet:
            if stream_this:
                console.print(f"[dim]Running {name} (streaming live output)...[/dim]")
            else:
                console.print(f"[dim]Running {name}...[/dim]", end="\r")
        res = _run_engine(name, eng_tier, cmd, parser_fn, stream_output=stream_this)
        results.append(res)
        status_label = (
            "[bold green]✓ PASS[/bold green]" if res.passed else "[bold red]✗ FAIL[/bold red]"
        )
        if not quiet:
            console.print(f"  {status_label} {name:<22} ({res.duration_seconds:.2f}s)")

    total_duration = time.perf_counter() - total_start
    scheduled_gates: tuple[tuple[str, str], ...] = ()
    if tier == "full" and scheduled_gates:
        inactive_gates = [
            EngineResult(
                name=gate_name,
                tier=gate_tier,
                command=[],
                duration_seconds=0.0,
                exit_code=0,
                passed=True,
                status="INACTIVE",
            )
            for gate_name, gate_tier in scheduled_gates
        ]
        results.extend(inactive_gates)
        if not quiet:
            for gate in inactive_gates:
                console.print(f"  [yellow]- INACTIVE[/yellow] {gate.name:<22} (scheduled)")

    all_passed = all(r.passed for r in results)

    # 1. Render CLI Table
    table = Table(title="\nQuality Gate Audit Summary", header_style="bold magenta")
    table.add_column("Engine", style="bold")
    table.add_column("Tier", justify="center")
    table.add_column("Duration", justify="right")
    table.add_column("Issues", justify="right")
    table.add_column("Status", justify="center")

    total_issues = 0
    all_issues_list: list[DiagnosticIssue] = []

    for r in results:
        total_issues += len(r.issues)
        all_issues_list.extend(r.issues)
        if r.status == "INACTIVE":
            status_str = "[bold yellow]INACTIVE[/bold yellow]"
            issues_str = "[dim]-[/dim]"
        elif r.passed:
            status_str = "[bold green]PASS[/bold green]"
            issues_str = "[green]0[/green]" if len(r.issues) == 0 else f"[red]{len(r.issues)}[/red]"
        else:
            status_str = "[bold red]FAIL[/bold red]"
            issues_str = "[green]0[/green]" if len(r.issues) == 0 else f"[red]{len(r.issues)}[/red]"
        table.add_row(r.name, r.tier, f"{r.duration_seconds:.2f}s", issues_str, status_str)

    console.print(table)

    # 2. Render Failure Diagnostics if any
    if not all_passed:
        console.print("\n[bold red]── Diagnostics / Failures Detected ──[/bold red]")
        for r in results:
            if not r.passed:
                console.print(f"\n[bold yellow]Engine:[/bold yellow] [bold red]{r.name}[/bold red]")
                if r.issues:
                    for iss in r.issues[:15]:  # Show top 15 issues per engine
                        console.print(
                            f"  [cyan]{iss.file}:{iss.line}[/cyan] [bold]{iss.code}[/bold] ({iss.severity}): {iss.message}"
                        )
                    if len(r.issues) > 15:
                        console.print(f"  [dim]... and {len(r.issues) - 15} more issues[/dim]")
                else:
                    # Generic output fallback
                    lines = r.raw_output.splitlines()[-10:]
                    console.print("  " + "\n  ".join(lines))

    # 3. Handle CSV / JSON Exports
    outputs_dir = ROOT_DIR / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    timestamp_str = datetime.now().isoformat()

    if export in ("csv", "all"):
        csv_file = (
            Path(output_path)
            if output_path and export == "csv"
            else outputs_dir / "audit_report.csv"
        )
        with open(csv_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "Timestamp",
                    "Engine",
                    "Tier",
                    "File",
                    "Line",
                    "Column",
                    "Code",
                    "Severity",
                    "Message",
                ]
            )
            if all_issues_list:
                for iss in all_issues_list:
                    writer.writerow(
                        [
                            timestamp_str,
                            iss.engine,
                            tier,
                            iss.file,
                            iss.line,
                            iss.column,
                            iss.code,
                            iss.severity,
                            iss.message,
                        ]
                    )
            else:
                writer.writerow(
                    [
                        timestamp_str,
                        "ALL_ENGINES",
                        tier,
                        "None",
                        0,
                        0,
                        "CLEAN",
                        "Info",
                        "All checks passed cleanly",
                    ]
                )
        console.print(
            f"\n[bold green]✓ Structured CSV audit report written to:[/bold green] {csv_file}"
        )

    if export in ("json", "all"):
        json_file = (
            Path(output_path)
            if output_path and export == "json"
            else outputs_dir / "audit_report.json"
        )
        pytest_res = next((r for r in results if r.name == "Pytest Suite"), None)
        pylint_res = next((r for r in results if r.name == "Pylint Deep Analysis"), None)
        payload = {
            "timestamp": timestamp_str,
            "repo_name": repo_cfg.repo_name,
            "src_scope": repo_cfg.src_scope,
            "tier": tier,
            "all_passed": all_passed,
            "total_duration_seconds": round(total_duration, 2),
            "total_issues": total_issues,
            "pytest_metrics": pytest_res.metrics if pytest_res else {},
            "pylint_score": pylint_res.summary if pylint_res else "",
            "engines": [
                {
                    "name": r.name,
                    "tier": r.tier,
                    "status": r.status,
                    "passed": r.passed,
                    "duration_seconds": round(r.duration_seconds, 2),
                    "exit_code": r.exit_code,
                    "issue_count": len(r.issues),
                    "summary": r.summary,
                    "metrics": r.metrics,
                    "issues": [asdict(iss) for iss in r.issues],
                }
                for r in results
            ],
        }
        with open(json_file, mode="w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        console.print(
            f"[bold green]✓ Structured JSON audit report written to:[/bold green] {json_file}"
        )

    # Summary Footer
    summary_color = "bold green" if all_passed else "bold red"
    status_text = "ALL QUALITY ENGINES PASSED" if all_passed else "QUALITY GATE FAILED"
    console.print(
        f"\n[{summary_color}]══ {status_text} (Total: {total_duration:.2f}s) ══[/{summary_color}]\n"
    )

    return 0 if all_passed else 1


def main() -> int:
    """CLI entrypoint for the unified quality gate."""
    parser = argparse.ArgumentParser(
        description="Unified Quality Gate & Multi-Engine Diagnostics Orchestration."
    )
    parser.add_argument(
        "--tier",
        choices=["fast", "full"],
        default="full",
        help="Quality verification tier ('fast' for pre-commit, 'full' for pre-push and CI).",
    )
    parser.add_argument(
        "--export",
        choices=["cli", "csv", "json", "all"],
        default="cli",
        help="Output format: cli table, structured csv, structured json, or all.",
    )
    parser.add_argument(
        "--output-path",
        type=str,
        default=None,
        help="Optional destination path for exported report file.",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Automatically apply safe formatting and lint fixes before running checks.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress intermediate execution progress logs.",
    )
    args = parser.parse_args()

    return run_quality_gate(
        tier=args.tier,
        export=args.export,
        output_path=args.output_path,
        auto_fix=args.fix,
        quiet=args.quiet,
    )


if __name__ == "__main__":
    sys.exit(main())
