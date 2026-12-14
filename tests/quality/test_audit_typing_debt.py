"""Tests for typing-debt and suppression auditor."""

from __future__ import annotations

from pathlib import Path

from scripts import audit_typing_debt as debt_auditor


def test_typing_debt_detects_all_debt_tokens(tmp_path: Path) -> None:
    sample = tmp_path / "sample.py"
    sample.write_text(
        "\n".join(
            [
                "from typing import Any, cast",
                "def f(x: Any) -> int:",
                "    y = cast(int, x)  # type: ignore[arg-type]",
                "    z = x  # pyright: ignore[reportUnknownVariableType]",
                "    # pylint: disable=too-many-statements",
                "    return y + z  # noqa: E501",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    findings = debt_auditor.scan_raw_findings(src_root=tmp_path)
    kinds = {f.debt_kind for f in findings}
    assert {"any", "cast", "type_ignore", "pyright_ignore", "pylint_disable", "noqa"} <= kinds


def test_typing_debt_baseline_and_incremental_failure(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    mod = src / "mod.py"
    mod.write_text(
        "import reportlab  # type: ignore[import-untyped]\n",
        encoding="utf-8",
    )
    baseline = tmp_path / "baseline.json"
    payload = debt_auditor.generate_baseline(src_root=src, baseline_path=baseline)
    assert payload["summary"] == {
        "total_findings": 1,
        "by_category": {"approved_external_boundary": 1},
        "by_kind": {"type_ignore": 1},
    }

    prohibited, counts = debt_auditor.audit_incremental(src_root=src, baseline_path=baseline)
    assert prohibited == []
    assert counts["approved_external_boundary"] == 1

    # Add unapproved new debt -> must fail incremental audit
    mod.write_text(
        "import reportlab  # type: ignore[import-untyped]\n"
        "from typing import Any\n"
        "def bad(v: Any) -> Any:\n"
        "    return v\n",
        encoding="utf-8",
    )
    prohibited_after, counts_after = debt_auditor.audit_incremental(
        src_root=src, baseline_path=baseline
    )
    assert len(prohibited_after) >= 2
    assert counts_after["prohibited_new_debt"] >= 2


def test_typing_debt_recognizes_allowlist_entries(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    (src / "adapter.py").write_text(
        "import reportlab  # type: ignore[import-untyped]\n",
        encoding="utf-8",
    )
    allowlist = tmp_path / "allowlist.json"
    allowlist.write_text(
        '{"schema_version": 1, "entries": [{"path": "adapter.py", "checker": "mypy", '
        '"code": "import-untyped", "category": "A", "reason": "No stubs", '
        '"owner": "Phase 47", "removal_condition": "Upstream stubs"}]}\n',
        encoding="utf-8",
    )
    prohibited, counts = debt_auditor.audit_incremental(
        src_root=src,
        baseline_path=tmp_path / "missing_baseline.json",
        allowlist_path=allowlist,
    )
    assert prohibited == []
    assert counts["approved_external_boundary"] == 1
