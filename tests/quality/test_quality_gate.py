"""Tests for unified quality_gate orchestration and reporting."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from scripts import quality_gate as qg


def test_quality_gate_propagates_failure_and_reports_inactive_gates(
    tmp_path: Path, monkeypatch: Any
) -> None:
    def fake_run_engine(
        name: str,
        tier: str,
        command: list[str],
        parser_fn: Any,
        *,
        stream_output: bool = False,
    ) -> qg.EngineResult:
        _ = (command, parser_fn, stream_output)
        passed = name != "Architecture Audit"
        return qg.EngineResult(
            name=name,
            tier=tier,
            command=["fake"],
            duration_seconds=0.01,
            exit_code=0 if passed else 1,
            passed=passed,
            status="PASS" if passed else "FAIL",
            issues=(
                []
                if passed
                else [
                    qg.DiagnosticIssue(
                        engine=name,
                        file="data/bad.py",
                        line=1,
                        column=0,
                        code="ARCH_DATA_BOUNDARY",
                        severity="Error",
                        message="Forbidden import",
                    )
                ]
            ),
        )

    monkeypatch.setattr(qg, "_run_engine", fake_run_engine)
    out_json = tmp_path / "audit.json"
    exit_code = qg.run_quality_gate(
        tier="full",
        export="json",
        output_path=str(out_json),
        quiet=True,
    )

    assert exit_code == 1
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    names = {e["name"]: e for e in payload["engines"]}
    assert "Doc Audit" in names
    assert "Architecture Audit" in names
    assert "Typing Debt Audit" in names
    assert names["Visual Regression"]["status"] == "PASS"
    assert names["Visual Regression"]["tier"] == "Full"
    assert names["Performance Budget"]["status"] == "PASS"
    assert names["Performance Budget"]["tier"] == "Full"
