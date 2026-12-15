"""Tests for AST architecture dependency boundary auditor."""

from __future__ import annotations

from pathlib import Path

from scripts import audit_architecture as arch_auditor


def _write_pkg_file(root: Path, rel: str, code: str) -> None:
    target = root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(code, encoding="utf-8")


def test_architecture_auditor_allows_valid_layer_imports(tmp_path: Path) -> None:
    _write_pkg_file(
        tmp_path,
        "presentation/page.py",
        "from pfetl_analytics_studio.analytics.service import AnalyticsService\n",
    )
    _write_pkg_file(
        tmp_path,
        "reports/exporter.py",
        "from pfetl_analytics_studio.visualization.charts import build_fig\n",
    )

    violations = arch_auditor.audit_directory(src_root=tmp_path)
    assert violations == []


def test_architecture_auditor_rejects_data_importing_presentation(tmp_path: Path) -> None:
    _write_pkg_file(
        tmp_path,
        "data/reader.py",
        "from pfetl_analytics_studio.presentation import shell\n",
    )

    violations = arch_auditor.audit_directory(src_root=tmp_path)
    assert len(violations) == 1
    assert violations[0].rule == "ARCH_DATA_BOUNDARY"


def test_architecture_auditor_rejects_analytics_importing_nicegui(tmp_path: Path) -> None:
    _write_pkg_file(
        tmp_path,
        "analytics/overview.py",
        "from nicegui import ui\n",
    )

    violations = arch_auditor.audit_directory(src_root=tmp_path)
    assert len(violations) == 1
    assert violations[0].rule == "ARCH_ANALYTICS_BOUNDARY"


def test_architecture_auditor_rejects_data_importing_semantic(tmp_path: Path) -> None:
    _write_pkg_file(
        tmp_path,
        "data/cache/query_cache.py",
        "from pfetl_analytics_studio.semantic.filters import FilterSet\n",
    )

    violations = arch_auditor.audit_directory(src_root=tmp_path)
    assert len(violations) == 1
    assert violations[0].rule == "ARCH_DATA_BOUNDARY"


def test_architecture_auditor_rejects_application_importing_nicegui_or_runtime(
    tmp_path: Path,
) -> None:
    _write_pkg_file(
        tmp_path,
        "application/session.py",
        "from nicegui import ui\n",
    )
    _write_pkg_file(
        tmp_path,
        "application/commands.py",
        "from pfetl_analytics_studio.runtime.server import run_server\n",
    )

    violations = arch_auditor.audit_directory(src_root=tmp_path)
    assert len(violations) == 2
    assert all(v.rule == "ARCH_APPLICATION_BOUNDARY" for v in violations)


def test_architecture_auditor_rejects_presentation_sqlite_and_persistence_leaks(
    tmp_path: Path,
) -> None:
    _write_pkg_file(
        tmp_path,
        "presentation/pages/reports.py",
        "import sqlite3\n",
    )
    _write_pkg_file(
        tmp_path,
        "persistence/repositories/profiles.py",
        "from pfetl_analytics_studio.pages import overview\n",
    )

    violations = arch_auditor.audit_directory(src_root=tmp_path)
    rules = {v.rule for v in violations}
    assert "ARCH_PRESENTATION_PERSISTENCE_BOUNDARY" in rules
    assert "ARCH_PERSISTENCE_BOUNDARY" in rules
