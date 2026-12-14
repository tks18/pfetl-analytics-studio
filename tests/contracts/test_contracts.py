"""Runtime and boundary tests for Phase 04 typed contract foundation."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError

from pfetl_analytics_studio.contracts import (
    CurrencyCode,
    DatasetId,
    JsonObject,
    MetricId,
    MonetaryAmount,
    PercentageValue,
    ProfileId,
    QueryParams,
    RatioValue,
    ReportId,
    RunId,
    SavedViewId,
    SuppressionAllowlist,
    SuppressionAllowlistEntry,
    SurfaceId,
    TabularRow,
)
from pfetl_analytics_studio.contracts.narrowing import (
    is_json_scalar,
    is_tabular_scalar,
    narrow_json_object,
    narrow_json_value,
    narrow_tabular_row,
)
from scripts import audit_typing_debt as debt_auditor


def test_json_narrowing_accepts_nested_payloads_and_rejects_objects() -> None:
    raw: object = {
        "run_id": "run_1",
        "count": 3,
        "ratio": 0.42,
        "ok": True,
        "missing": None,
        "items": [{"tag": "a"}, 1, False],
    }
    obj: JsonObject = narrow_json_object(raw)
    assert obj["run_id"] == "run_1"
    assert is_json_scalar("hello")
    assert not is_json_scalar(date(2026, 1, 1))

    with pytest.raises(TypeError):
        narrow_json_value({"bad": object()})

    with pytest.raises(TypeError):
        narrow_json_object(["not", "a", "dict"])


def test_tabular_and_query_contracts_support_db_scalars() -> None:
    raw_row: object = {
        "as_of": date(2026, 3, 31),
        "ts": datetime(2026, 3, 31, 12, 0, 0),
        "amount": Decimal("1234.56"),
        "flag": True,
        "note": None,
    }
    row: TabularRow = narrow_tabular_row(raw_row)
    assert row["amount"] == Decimal("1234.56")
    assert is_tabular_scalar(Decimal("1.0"))
    assert not is_tabular_scalar({"nested": "dict"})

    with pytest.raises(TypeError):
        narrow_tabular_row({"nested": {"a": 1}})

    positional: QueryParams = ("run_1", date(2026, 1, 1), Decimal("10.5"), None)
    named: QueryParams = {"run_id": "run_1", "limit": 50}
    assert len(positional) == 4
    assert isinstance(named, Mapping)
    assert named["limit"] == 50


def test_semantic_identifiers_and_numeric_aliases() -> None:
    profile = ProfileId("prof_1")
    run = RunId("run_1")
    metric = MetricId("portfolio_xirr")
    dataset = DatasetId("gold_wealth")
    surface = SurfaceId("gold.net_worth")
    report = ReportId("rep_1")
    saved_view = SavedViewId("view_1")
    currency: CurrencyCode = "INR"
    amount: MonetaryAmount = 1000.0
    pct: PercentageValue = 12.5
    ratio: RatioValue = 0.125

    assert profile == "prof_1"
    assert run == "run_1"
    assert metric == "portfolio_xirr"
    assert dataset == "gold_wealth"
    assert surface == "gold.net_worth"
    assert report == "rep_1"
    assert saved_view == "view_1"
    assert currency == "INR"
    assert amount == 1000.0
    assert pct == 12.5
    assert ratio == 0.125


def test_suppression_allowlist_validates_repo_manifest_and_rejects_cat_c() -> None:
    manifest_path = Path(".planning/studio-2.0/typing-suppression-allowlist.json")
    allowlist = SuppressionAllowlist.model_validate_json(manifest_path.read_text(encoding="utf-8"))
    assert allowlist.schema_version == 1
    assert len(allowlist.entries) >= 3

    with pytest.raises(ValidationError):
        SuppressionAllowlistEntry(
            path="pages/bad.py",
            checker="mypy",
            code="arg-type",
            category="C",  # type: ignore[arg-type]
            reason="Not allowed",
            owner="none",
            removal_condition="never",
        )


def test_contracts_package_has_zero_typing_debt() -> None:
    contracts_dir = Path("src/pfetl_analytics_studio/contracts")
    findings = debt_auditor.scan_raw_findings(src_root=contracts_dir)
    assert findings == []
