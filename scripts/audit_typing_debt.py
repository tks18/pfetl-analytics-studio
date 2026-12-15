#!/usr/bin/env python3
"""AST and comment-level typing-debt and suppression auditor for Studio 2.0.

Owns
----
- Detection of ``Any``, ``cast(...)``, ``type: ignore``, ``pyright: ignore``,
  ``pylint: disable``, and ``noqa`` across ``src/pfetl_analytics_studio``.
- Classification into approved external boundaries (Category A), approved
  framework boundaries (Category B), tracked legacy debt, and prohibited new debt.
- Baseline manifest generation and incremental enforcement against the manifest.

Does not own
-------------
- Type checking itself (owned by Mypy/Pyright) or AST docstring auditing.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import TypeGuard

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts._repo_config import discover_repo

if sys.platform == "win32":
    reconfig_out = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfig_out):
        reconfig_out(encoding="utf-8", errors="replace")

_REPO_CFG = discover_repo()
ROOT_DIR = _REPO_CFG.repo_root
SRC_ROOT = _REPO_CFG.src_root
DEFAULT_BASELINE_PATH = _REPO_CFG.typing_baseline_path or (
    ROOT_DIR / ".planning" / "studio-2.0" / "typing-debt-baseline.json"
)
DEFAULT_ALLOWLIST_PATH = ROOT_DIR / ".planning" / "studio-2.0" / "typing-suppression-allowlist.json"

_CHECKER_TO_DEBT_KIND: dict[str, str] = {
    "mypy": "type_ignore",
    "pyright": "pyright_ignore",
    "pylint": "pylint_disable",
    "ruff": "noqa",
}

_RE_TYPE_IGNORE = re.compile(r"#\s*type:\s*ignore(?:\[([^\]]+)\])?")
_RE_PYRIGHT_IGNORE = re.compile(r"#\s*pyright:\s*ignore(?:\[([^\]]+)\])?")
_RE_PYLINT_DISABLE = re.compile(r"#\s*pylint:\s*disable=([^\s#]+)")
_RE_NOQA = re.compile(r"#\s*noqa(?::\s*([A-Z0-9,\s]+))?")

_EXTERNAL_UNTYPED_MARKERS = (
    "import-untyped",
    "reportlab",
    "xlsxwriter",
    "kaleido",
    "pystray",
    "pptx",
    "pillow",
    "PIL",
)

_FRAMEWORK_BOUNDARY_MARKERS = (
    "nicegui",
    "plotly",
    "on_click",
    "on_change",
    "ui.",
    "ARG",
)


@dataclass(frozen=True, slots=True)
class TypingDebtFinding:
    """Single detected typing-debt or suppression occurrence.

    Parameters
    ----------
    file : str
        Relative POSIX path under the audited source root.
    line : int
        1-based line number of the finding.
    debt_kind : str
        Token kind (``any``, ``cast``, ``type_ignore``, ``pyright_ignore``,
        ``pylint_disable``, ``noqa``).
    code : str
        Checker rule code if present, otherwise ``""``.
    category : str
        Classification (``approved_external_boundary``,
        ``approved_framework_boundary``, ``legacy_debt``, ``prohibited_new_debt``).
    owner_phase : str
        Owning Studio 2.0 migration/removal phase or ``"none"`` for approved boundaries.
    justification : str
        Concise rationale for the classification.
    fingerprint : str
        Stable content-based fingerprint independent of line shifts.
    """

    file: str
    line: int
    debt_kind: str
    code: str
    category: str
    owner_phase: str
    justification: str
    fingerprint: str

    def to_dict(self) -> dict[str, object]:
        """Serialize finding into a JSON-compatible dictionary."""
        return {
            "file": self.file,
            "line": self.line,
            "debt_kind": self.debt_kind,
            "code": self.code,
            "category": self.category,
            "owner_phase": self.owner_phase,
            "justification": self.justification,
            "fingerprint": self.fingerprint,
        }


def _infer_owner_phase(rel_posix: str, code: str) -> str:
    """Map a Studio 1.2.4 file path to its Phase 02 migration owner phase."""
    if rel_posix.startswith("data/catalog"):
        return "Phase 06"
    if rel_posix.startswith("data/"):
        return "Phase 05"
    if rel_posix.startswith("semantic/"):
        return "Phase 07"
    if rel_posix in (
        "app.py",
        "context.py",
        "profile.py",
        "cli.py",
        "server.py",
        "tray.py",
        "resources.py",
        "__init__.py",
        "__main__.py",
    ):
        return "Phase 08"
    if rel_posix == "state.py":
        return "Phase 09"
    if "overview" in rel_posix:
        return "Phase 19-21"
    if "household" in rel_posix or any(
        k in rel_posix
        for k in (
            "charts_income",
            "charts_expense",
            "charts_budget_cashflow",
            "charts_transactions",
        )
    ):
        return "Phase 22-27"
    if "wealth" in rel_posix:
        return "Phase 28-31"
    if "investments" in rel_posix or "lot_detail" in rel_posix:
        return "Phase 32-38"
    if "tax" in rel_posix and not rel_posix.startswith("reports/"):
        return "Phase 39-42"
    if "fire" in rel_posix and not rel_posix.startswith("reports/"):
        return "Phase 43-44"
    if "operations" in rel_posix and not rel_posix.startswith("reports/"):
        return "Phase 45"
    if "explorer" in rel_posix:
        return "Phase 46"
    if rel_posix.startswith("reports/") or "report" in rel_posix:
        return "Phase 47"
    if rel_posix.startswith("ui/"):
        return "Phase 13-16"
    if "too-many-lines" in code or "too-many-statements" in code:
        return "Phase 19-47"
    return "Phase 10-48"


def _classify_baseline_finding(
    rel_posix: str,
    debt_kind: str,
    code: str,
    line_text: str,
) -> tuple[str, str, str]:
    """Classify a baseline finding into category, owner_phase, and justification."""
    combined = f"{code} {line_text}"
    if debt_kind in ("type_ignore", "pyright_ignore") and any(
        marker in combined for marker in _EXTERNAL_UNTYPED_MARKERS
    ):
        return (
            "approved_external_boundary",
            "none",
            "Category A: missing third-party library typing at external boundary.",
        )

    if debt_kind in ("type_ignore", "pyright_ignore", "noqa") and (
        rel_posix.startswith(("ui/", "pages/", "reports/"))
        and any(marker in combined for marker in _FRAMEWORK_BOUNDARY_MARKERS)
    ):
        return (
            "approved_framework_boundary",
            "Phase 13-17",
            "Category B: dynamic UI/chart framework boundary pending typed adapter.",
        )

    owner = _infer_owner_phase(rel_posix, code)
    if debt_kind == "pylint_disable" and (
        "too-many-lines" in code or "too-many-statements" in code
    ):
        return (
            "legacy_debt",
            owner,
            f"Legacy structural Pylint suppression assigned to {owner} decomposition.",
        )

    return (
        "legacy_debt",
        owner,
        f"Pre-existing Studio 1.2.4 {debt_kind} debt assigned to {owner}.",
    )


def _compute_fingerprint(
    rel_posix: str, debt_kind: str, code: str, line_text: str, occ_idx: int
) -> str:
    """Compute a deterministic fingerprint independent of line-number shifts."""
    normalized = " ".join(line_text.strip().split())
    payload = f"{rel_posix}|{debt_kind}|{code}|{normalized}|{occ_idx}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def scan_raw_findings(src_root: Path | None = None) -> list[TypingDebtFinding]:
    """Scan all Python files under ``src_root`` for typing-debt and suppressions.

    Parameters
    ----------
    src_root : Path | None, optional
        Root source directory to scan. Defaults to ``src/pfetl_analytics_studio``.

    Returns
    -------
    list[TypingDebtFinding]
        All raw findings classified with baseline-style metadata.
    """
    root = (src_root or SRC_ROOT).resolve()
    findings: list[TypingDebtFinding] = []

    for py_file in sorted(root.rglob("*.py")):
        rel_posix = py_file.relative_to(root).as_posix()
        text = py_file.read_text(encoding="utf-8")
        lines = text.splitlines()
        occ_counter: Counter[tuple[str, str, str]] = Counter()

        def _add(lineno: int, debt_kind: str, code: str) -> None:
            line_text = lines[lineno - 1] if 1 <= lineno <= len(lines) else ""
            norm_key = (debt_kind, code, " ".join(line_text.strip().split()))
            occ_idx = occ_counter[norm_key]
            occ_counter[norm_key] += 1
            fp = _compute_fingerprint(rel_posix, debt_kind, code, line_text, occ_idx)
            cat, owner, just = _classify_baseline_finding(rel_posix, debt_kind, code, line_text)
            findings.append(
                TypingDebtFinding(
                    file=rel_posix,
                    line=lineno,
                    debt_kind=debt_kind,
                    code=code,
                    category=cat,
                    owner_phase=owner,
                    justification=just,
                    fingerprint=fp,
                )
            )

        # 1. AST scan for Any and cast(...)
        try:
            tree = ast.parse(text, filename=str(py_file))
        except SyntaxError:
            tree = None

        if tree is not None:
            for node in ast.walk(tree):
                if isinstance(node, ast.Name) and node.id == "Any":
                    _add(node.lineno, "any", "Any")
                elif (
                    isinstance(node, ast.Attribute)
                    and isinstance(node.value, ast.Name)
                    and node.value.id == "typing"
                    and node.attr == "Any"
                ):
                    _add(node.lineno, "any", "typing.Any")
                elif isinstance(node, ast.Call):
                    func = node.func
                    if (isinstance(func, ast.Name) and func.id == "cast") or (
                        isinstance(func, ast.Attribute)
                        and isinstance(func.value, ast.Name)
                        and func.value.id == "typing"
                        and func.attr == "cast"
                    ):
                        _add(node.lineno, "cast", "cast")

        # 2. Comment scan for suppressions
        for idx, line_text in enumerate(lines, start=1):
            if m := _RE_TYPE_IGNORE.search(line_text):
                _add(idx, "type_ignore", (m.group(1) or "unscoped").strip())
            if m := _RE_PYRIGHT_IGNORE.search(line_text):
                _add(idx, "pyright_ignore", (m.group(1) or "unscoped").strip())
            if m := _RE_PYLINT_DISABLE.search(line_text):
                _add(idx, "pylint_disable", m.group(1).strip())
            if m := _RE_NOQA.search(line_text):
                _add(idx, "noqa", (m.group(1) or "unscoped").strip())

    return findings


def generate_baseline(
    src_root: Path | None = None,
    baseline_path: Path | None = None,
) -> dict[str, object]:
    """Generate and write the typing-debt baseline manifest JSON."""
    findings = scan_raw_findings(src_root=src_root)
    target = (baseline_path or DEFAULT_BASELINE_PATH).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)

    by_category = Counter(f.category for f in findings)
    by_kind = Counter(f.debt_kind for f in findings)

    payload: dict[str, object] = {
        "schema_version": 1,
        "scope": "src/pfetl_analytics_studio",
        "summary": {
            "total_findings": len(findings),
            "by_category": dict(sorted(by_category.items())),
            "by_kind": dict(sorted(by_kind.items())),
        },
        "entries": [f.to_dict() for f in findings],
    }
    target.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def _is_object_dict(value: object) -> TypeGuard[dict[object, object]]:
    """Narrow ``object`` to ``dict[object, object]`` for strict type checkers."""
    return isinstance(value, dict)


def _is_object_list(value: object) -> TypeGuard[list[object]]:
    """Narrow ``object`` to ``list[object]`` for strict type checkers."""
    return isinstance(value, list)


def _load_json_entries(path: Path) -> list[dict[object, object]]:
    """Load the ``entries`` dict list from a Studio 2.0 JSON manifest."""
    if not path.exists():
        return []
    raw_obj: object = json.loads(path.read_text(encoding="utf-8"))
    if not _is_object_dict(raw_obj):
        return []
    entries_obj = raw_obj.get("entries", [])
    if not _is_object_list(entries_obj):
        return []
    return [entry for entry in entries_obj if _is_object_dict(entry)]


def _load_allowlist_rules(allowlist_path: Path | None = None) -> dict[tuple[str, str, str], str]:
    """Load approved (path, debt_kind, code) -> category mappings from allowlist JSON."""
    a_path = (allowlist_path or DEFAULT_ALLOWLIST_PATH).resolve()
    rules: dict[tuple[str, str, str], str] = {}
    for entry in _load_json_entries(a_path):
        path = entry.get("path")
        checker = entry.get("checker")
        code = entry.get("code")
        cat = entry.get("category")
        if (
            isinstance(path, str)
            and isinstance(checker, str)
            and isinstance(code, str)
            and cat in ("A", "B")
        ):
            debt_kind = _CHECKER_TO_DEBT_KIND.get(checker, checker)
            mapped_cat = (
                "approved_external_boundary" if cat == "A" else "approved_framework_boundary"
            )
            rules[(path, debt_kind, code)] = mapped_cat
    return rules


def audit_incremental(
    src_root: Path | None = None,
    baseline_path: Path | None = None,
    allowlist_path: Path | None = None,
) -> tuple[list[TypingDebtFinding], dict[str, int]]:
    """Evaluate current source against baseline and allowlist; return prohibited findings.

    Parameters
    ----------
    src_root : Path | None, optional
        Source directory to audit. Defaults to ``src/pfetl_analytics_studio``.
    baseline_path : Path | None, optional
        Path to baseline manifest JSON. Defaults to
        ``.planning/studio-2.0/typing-debt-baseline.json``.
    allowlist_path : Path | None, optional
        Path to suppression allowlist JSON. Defaults to
        ``.planning/studio-2.0/typing-suppression-allowlist.json``.

    Returns
    -------
    tuple[list[TypingDebtFinding], dict[str, int]]
        Tuple of ``(prohibited_new_findings, category_counts)``.
    """
    b_path = (baseline_path or DEFAULT_BASELINE_PATH).resolve()
    approved_fps: set[str] = {
        fp
        for entry in _load_json_entries(b_path)
        if isinstance((fp := entry.get("fingerprint")), str)
    }

    allowlist_rules = _load_allowlist_rules(allowlist_path)
    current = scan_raw_findings(src_root=src_root)
    prohibited: list[TypingDebtFinding] = []
    counts: dict[str, int] = {
        "approved_external_boundary": 0,
        "approved_framework_boundary": 0,
        "legacy_debt": 0,
        "prohibited_new_debt": 0,
    }

    for item in current:
        allow_cat = allowlist_rules.get((item.file, item.debt_kind, item.code))
        if allow_cat is not None:
            counts[allow_cat] = counts.get(allow_cat, 0) + 1
        elif item.fingerprint in approved_fps:
            counts[item.category] = counts.get(item.category, 0) + 1
        else:
            new_item = TypingDebtFinding(
                file=item.file,
                line=item.line,
                debt_kind=item.debt_kind,
                code=item.code,
                category="prohibited_new_debt",
                owner_phase="current",
                justification="New typing debt or suppression not in approved baseline.",
                fingerprint=item.fingerprint,
            )
            prohibited.append(new_item)
            counts["prohibited_new_debt"] += 1

    return prohibited, counts


def main() -> int:
    """Run typing-debt audit or baseline generation CLI."""
    parser = argparse.ArgumentParser(
        description="Typing-debt and suppression auditor for PFETL Analytics Studio."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Optional Studio source root directory.",
    )
    parser.add_argument(
        "--baseline",
        type=Path,
        default=None,
        help="Optional baseline manifest JSON path.",
    )
    parser.add_argument(
        "--generate-baseline",
        action="store_true",
        help="Generate/refresh the baseline manifest from current source.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output structured JSON.",
    )
    args = parser.parse_args()

    if args.generate_baseline:
        payload = generate_baseline(src_root=args.root, baseline_path=args.baseline)
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            print(f"Baseline written: {payload['summary']}")
        return 0

    prohibited, counts = audit_incremental(src_root=args.root, baseline_path=args.baseline)

    if args.json:
        print(
            json.dumps(
                {
                    "summary": counts,
                    "violations": [v.to_dict() for v in prohibited],
                },
                indent=2,
            )
        )
        return 1 if prohibited else 0

    print("=" * 80)
    print("Typing-Debt & Suppression Auditor | Scope: src/pfetl_analytics_studio")
    print("=" * 80)
    print(f"Baseline summary: {counts}")
    if not prohibited:
        print("[PASS] Zero new unapproved typing debt or suppressions detected.")
        print("=" * 80)
        return 0

    for v in prohibited:
        print(f"  [{v.debt_kind}] {v.file}:{v.line} ({v.code})")
        print(f"      {v.justification}")
    print(f"\nTotal prohibited new debt findings: {len(prohibited)}")
    print("=" * 80)
    return 1


if __name__ == "__main__":
    sys.exit(main())
