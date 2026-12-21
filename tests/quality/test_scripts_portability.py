"""Tests for project-agnostic script discovery, dynamic PR metrics, and prereleases."""

from __future__ import annotations

from pathlib import Path

import pytest

from scripts import _repo_config
from scripts._repo_config import discover_repo
from scripts.create_pr import format_audit_markdown
from scripts.create_releases import (
    base_core_version,
    build_promoted_release_notes,
    classify_version_channel,
    filter_releases_by_channel,
    is_prerelease_version,
    parse_changelog,
)
from scripts.quality_gate import parse_pylint_metrics, parse_pytest_metrics


def test_discover_repo_works_on_generic_external_project(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Confirm ``_repo_config`` auto-discovers any Python repository without PFETL settings."""
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "acme-toolkit"\n[tool.pytest.ini_options]\ntestpaths = ["tests"]\n',
        encoding="utf-8",
    )
    pkg_dir = tmp_path / "src" / "acme_toolkit"
    pkg_dir.mkdir(parents=True)
    (pkg_dir / "__init__.py").write_text('"""Acme toolkit."""\n', encoding="utf-8")
    (tmp_path / "tests").mkdir()

    def _fake_git_output(_repo_root: Path, *args: str) -> str:
        if args == ("rev-parse", "--abbrev-ref", "HEAD"):
            return "feature-branch"
        if args == ("symbolic-ref", "refs/remotes/origin/HEAD"):
            return "refs/remotes/origin/feature-branch"
        if args == ("rev-parse", "--verify", "master"):
            return "deadbeef"
        return ""

    monkeypatch.setattr(_repo_config, "_git_output", _fake_git_output)

    cfg = discover_repo(tmp_path)
    assert cfg.repo_name == "acme-toolkit"
    assert cfg.package_name == "acme_toolkit"
    assert cfg.src_scope == "src/acme_toolkit"
    assert cfg.tests_dir == (tmp_path / "tests").resolve()
    assert cfg.inactive_gates == ()
    assert cfg.current_branch == "feature-branch"
    assert cfg.default_base_branch == "master"


def test_discover_repo_branch_fallback_without_git(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Confirm source-archive fallback resolves default branches when git is unavailable."""
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "archive-app"\n', encoding="utf-8")
    def _empty_git_output(_repo_root: Path, *_args: str) -> str:
        return ""

    monkeypatch.setattr(_repo_config, "_git_output", _empty_git_output)

    cfg = discover_repo(tmp_path)
    assert cfg.current_branch == "dev"
    assert cfg.default_base_branch == "main"


def test_quality_gate_dynamic_pytest_and_pylint_parsers() -> None:
    """Verify Pytest pass/fail/skip/total and Pylint rating extraction."""
    metrics, summary = parse_pytest_metrics(
        "collected 231 items\n... 229 passed, 2 skipped in 94.12s\n"
    )
    assert metrics["passed"] == 229
    assert metrics["skipped"] == 2
    assert metrics["total"] == 231
    assert "229/231 passed" in summary
    assert "2 skipped" in summary

    p_metrics, p_summary = parse_pylint_metrics(
        "Your code has been rated at 9.87/10 (previous run: 9.80/10, +0.07)"
    )
    assert p_metrics["score"] == 9.87
    assert p_summary == "9.87/10"


def test_create_pr_markdown_renders_inactive_and_dynamic_counts() -> None:
    """INACTIVE gates must render as INACTIVE and test counts must never be hardcoded."""
    audit_data = {
        "timestamp": "2026-12-15T18:55:00",
        "tier": "full",
        "all_passed": True,
        "total_duration_seconds": 142.5,
        "pytest_metrics": {"passed": 227, "failed": 0, "skipped": 0, "errors": 0, "total": 227},
        "pylint_score": "10.00/10",
        "engines": [
            {
                "name": "Mypy Typecheck",
                "tier": "Fast",
                "status": "PASS",
                "passed": True,
                "duration_seconds": 1.1,
                "issue_count": 0,
            },
            {
                "name": "Pyright Typecheck",
                "tier": "Full",
                "status": "PASS",
                "passed": True,
                "duration_seconds": 18.0,
                "issue_count": 0,
            },
            {
                "name": "Pylint Deep Analysis",
                "tier": "Full",
                "status": "PASS",
                "passed": True,
                "duration_seconds": 25.0,
                "issue_count": 0,
                "summary": "10.00/10",
            },
            {
                "name": "Pytest Suite",
                "tier": "Full",
                "status": "PASS",
                "passed": True,
                "duration_seconds": 98.4,
                "issue_count": 0,
                "summary": "227/227 passed",
            },
            {
                "name": "Visual Regression (Ph 16/17)",
                "tier": "Full",
                "status": "INACTIVE",
                "passed": True,
                "duration_seconds": 0.0,
                "issue_count": 0,
            },
        ],
    }

    md = format_audit_markdown(audit_data, head_branch="dev", base_branch="master")
    assert "| Visual Regression (Ph 16/17) | Full | — | — | ⏸️ INACTIVE |" in md
    assert "| Pytest Suite (227/227 passed) | Full | 98.40s | 0 | ✅ PASS |" in md
    assert "227/227 Pytest passed" in md
    assert "90/90" not in md


def test_release_prerelease_channels_and_promotion(tmp_path: Path) -> None:
    """Verify PEP 440 / SemVer prerelease detection, filtering, and promotion notes."""
    assert classify_version_channel("1.4.0a1") == "alpha"
    assert classify_version_channel("v1.4.0-alpha.2") == "alpha"
    assert classify_version_channel("1.4.0b1") == "beta"
    assert classify_version_channel("v1.4.0-beta.3") == "beta"
    assert classify_version_channel("1.4.0rc1") == "rc"
    assert classify_version_channel("v1.4.0-rc.2") == "rc"
    assert classify_version_channel("v1.4.0") == "final"
    assert is_prerelease_version("1.4.0rc1") is True
    assert is_prerelease_version("1.4.0") is False
    assert base_core_version("v1.4.0-rc.2") == "1.4.0"

    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(
        "## [1.4.0rc1] - 2026-12-15\n- RC hardening.\n\n"
        "## [1.4.0b1] - 2026-12-10\n- Beta UI preview.\n\n"
        "## [1.3.0] - 2026-12-01\n- Previous GA.\n",
        encoding="utf-8",
    )
    entries = parse_changelog(changelog)
    assert len(filter_releases_by_channel(entries, "prerelease")) == 2
    assert len(filter_releases_by_channel(entries, "rc")) == 1
    assert len(filter_releases_by_channel(entries, "final")) == 1

    promoted = build_promoted_release_notes(
        entries,
        "1.4.0",
        from_prerelease="v1.4.0rc1",
    )
    assert "General Availability" in promoted
    assert "v1.4.0rc1" in promoted
    assert "RC hardening." in promoted
