"""Tests for AST documentation auditor."""

from __future__ import annotations

from pathlib import Path

from scripts import audit_documentation as doc_auditor


def test_doc_auditor_targets_studio_src_root() -> None:
    assert doc_auditor.SRC_ROOT.parts[-2:] == ("src", "pfetl_analytics_studio")
    assert doc_auditor.SRC_ROOT.exists()


def test_doc_auditor_detects_missing_module_docstring(tmp_path: Path) -> None:
    mod = tmp_path / "sample.py"
    mod.write_text("x = 1\n", encoding="utf-8")

    violations = doc_auditor.run_audit(src_root=tmp_path)
    rules = [v.rule for v in violations]
    assert "MISSING_MODULE_DOCSTRING" in rules


def test_doc_auditor_detects_missing_ownership_contract(tmp_path: Path) -> None:
    pkg = tmp_path / "subpkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text(
        '"""Subpackage without boundary headings."""\n', encoding="utf-8"
    )

    violations = doc_auditor.run_audit(src_root=tmp_path)
    rules = [v.rule for v in violations]
    assert "MISSING_OWNERSHIP_CONTRACT" in rules


def test_doc_auditor_accepts_compliant_module_and_package(tmp_path: Path) -> None:
    pkg = tmp_path / "goodpkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text(
        '"""Good package.\n\nOwns\n----\n- Everything.\n\nDoes not own\n-------------\n- Nothing.\n"""\n',
        encoding="utf-8",
    )
    (pkg / "mod.py").write_text(
        '"""Good module."""\n\ndef compute(value: int) -> int:\n    """Return value."""\n    return value\n',
        encoding="utf-8",
    )

    violations = doc_auditor.run_audit(src_root=tmp_path)
    assert violations == []
