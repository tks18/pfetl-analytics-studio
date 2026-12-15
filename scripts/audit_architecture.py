#!/usr/bin/env python3
"""AST-level architecture dependency boundary auditor for PFETL Analytics Studio.

Owns
----
- Static AST inspection of module import edges under ``src/pfetl_analytics_studio``.
- Enforcement of Studio 2.0 layer-direction rules and forbidden import boundaries.
- Structured CLI and JSON reporting for Quality Gate integration.

Does not own
-------------
- Runtime dependency injection, typing-debt scanning, or docstring auditing.
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from dataclasses import dataclass
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts._repo_config import discover_repo

if sys.platform == "win32":
    reconfig_out = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfig_out):
        reconfig_out(encoding="utf-8", errors="replace")

_REPO_CFG = discover_repo()
SRC_ROOT = _REPO_CFG.src_root
PACKAGE_PREFIX = _REPO_CFG.package_name

_DATA_CONCRETE_READERS = (
    "data.duckdb_reader",
    "data.control_plane_reader",
    "data.log_reader",
    "data.duckdb.reader",
    "data.control_plane.reader",
    "data.logs.reader",
)

_UI_LAYERS = ("presentation", "pages", "ui")


@dataclass(frozen=True, slots=True)
class ArchitectureViolation:
    """Normalized architecture import boundary violation.

    Parameters
    ----------
    file : str
        Relative path to the offending source module.
    line : int
        Line number of the offending import statement.
    source_layer : str
        Owning architectural layer of the importing module.
    target_import : str
        Resolved imported module path that violated the boundary.
    rule : str
        Machine-readable rule identifier.
    message : str
        Human-readable explanation of the forbidden dependency.
    """

    file: str
    line: int
    source_layer: str
    target_import: str
    rule: str
    message: str

    def to_dict(self) -> dict[str, object]:
        """Serialize violation into a JSON-compatible dictionary."""
        return {
            "file": self.file,
            "line": self.line,
            "source_layer": self.source_layer,
            "target_import": self.target_import,
            "rule": self.rule,
            "message": self.message,
        }


def _resolve_relative_import(
    rel_file: Path, level: int, module: str | None, package_name: str
) -> str:
    """Resolve a relative ``from ... import ...`` into a dotted module path."""
    parts = list(rel_file.with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    else:
        parts = parts[:-1]

    up = max(level - 1, 0)
    base_parts = parts[: len(parts) - up] if up <= len(parts) else []
    full_parts = [package_name, *base_parts]
    if module:
        full_parts.extend(module.split("."))
    return ".".join(full_parts)


def _strip_package_prefix(target: str, package_name: str) -> str:
    """Strip leading ``<package_name>.`` when checking internal sub-paths."""
    prefix = f"{package_name}."
    if target.startswith(prefix):
        return target[len(prefix) :]
    return target


def _matches_prefix(target: str, prefixes: tuple[str, ...]) -> bool:
    """Return True if ``target`` equals or is nested under any prefix."""
    return any(target == p or target.startswith(f"{p}.") for p in prefixes)


def _classify_source_layer(rel_posix: str) -> str:
    """Determine the source architectural layer from a relative POSIX path."""
    top = rel_posix.split("/", 1)[0]
    if top.endswith(".py"):
        stem = top[:-3]
        if stem in ("cli", "server", "tray", "resources"):
            return "runtime"
        if stem == "state":
            return "persistence"
        if stem == "app":
            return "presentation"
        return "application"
    return top


def _check_target_import(
    rel_posix: str,
    line: int,
    source_layer: str,
    raw_target: str,
    package_name: str,
) -> ArchitectureViolation | None:
    """Evaluate a single resolved import edge against Studio 2.0 boundary rules."""
    target = _strip_package_prefix(raw_target, package_name)
    is_internal = raw_target == package_name or raw_target.startswith(f"{package_name}.")
    is_nicegui = target == "nicegui" or target.startswith("nicegui.")
    is_sqlite = target == "sqlite3" or target.startswith("sqlite3.")

    if not is_internal and not is_nicegui and not is_sqlite:
        return None

    def _viol(rule: str, msg: str) -> ArchitectureViolation:
        return ArchitectureViolation(
            file=rel_posix,
            line=line,
            source_layer=source_layer,
            target_import=raw_target,
            rule=rule,
            message=msg,
        )

    if source_layer == "data":
        if is_nicegui or _matches_prefix(target, (*_UI_LAYERS, "semantic", "analytics", "reports")):
            return _viol(
                "ARCH_DATA_BOUNDARY",
                f"Data layer must not import '{raw_target}'.",
            )

    if source_layer == "semantic":
        if is_nicegui or _matches_prefix(target, (*_UI_LAYERS, "analytics", "runtime")):
            return _viol(
                "ARCH_SEMANTIC_BOUNDARY",
                f"Semantic layer must not import '{raw_target}'.",
            )

    if source_layer == "analytics":
        if is_nicegui or _matches_prefix(target, (*_UI_LAYERS, "runtime")):
            return _viol(
                "ARCH_ANALYTICS_BOUNDARY",
                f"Analytics layer must not import '{raw_target}'.",
            )

    if source_layer == "visualization":
        if is_nicegui or _matches_prefix(
            target, (*_UI_LAYERS, "persistence", *_DATA_CONCRETE_READERS)
        ):
            return _viol(
                "ARCH_VISUALIZATION_BOUNDARY",
                f"Visualization layer must remain framework/IO-neutral; forbidden '{raw_target}'.",
            )

    if source_layer == "persistence":
        if is_nicegui or _matches_prefix(
            target, (*_UI_LAYERS, "visualization", "analytics", "reports", "runtime")
        ):
            return _viol(
                "ARCH_PERSISTENCE_BOUNDARY",
                f"Persistence layer must not import '{raw_target}'.",
            )

    if source_layer in ("presentation", "pages"):
        if _matches_prefix(target, _DATA_CONCRETE_READERS):
            return _viol(
                "ARCH_PRESENTATION_DATA_BOUNDARY",
                f"Presentation/pages must not import concrete data reader '{raw_target}'.",
            )
        if is_sqlite or _matches_prefix(target, ("persistence.database",)):
            return _viol(
                "ARCH_PRESENTATION_PERSISTENCE_BOUNDARY",
                f"Presentation/pages must not access SQLite directly ('{raw_target}').",
            )

    if source_layer == "application":
        if is_nicegui or _matches_prefix(target, (*_UI_LAYERS, "runtime")):
            return _viol(
                "ARCH_APPLICATION_BOUNDARY",
                f"Application layer must remain NiceGUI/runtime-free; forbidden '{raw_target}'.",
            )

    return None


def audit_directory(
    src_root: Path | None = None,
    package_name: str = PACKAGE_PREFIX,
) -> list[ArchitectureViolation]:
    """Scan all Python modules under ``src_root`` for forbidden import edges.

    Parameters
    ----------
    src_root : Path | None, optional
        Root package directory to scan. Defaults to ``src/pfetl_analytics_studio``.
    package_name : str, optional
        Top-level import package name used to resolve internal imports.

    Returns
    -------
    list[ArchitectureViolation]
        All detected architecture boundary violations sorted by file and line.
    """
    root = (src_root or SRC_ROOT).resolve()
    violations: list[ArchitectureViolation] = []

    for py_file in sorted(root.rglob("*.py")):
        rel_path = py_file.relative_to(root)
        rel_posix = rel_path.as_posix()
        source_layer = _classify_source_layer(rel_posix)

        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError as exc:
            violations.append(
                ArchitectureViolation(
                    file=rel_posix,
                    line=exc.lineno or 1,
                    source_layer=source_layer,
                    target_import="<syntax-error>",
                    rule="ARCH_PARSE_ERROR",
                    message=f"Failed to parse AST: {exc}",
                )
            )
            continue

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    viol = _check_target_import(
                        rel_posix, node.lineno, source_layer, alias.name, package_name
                    )
                    if viol is not None:
                        violations.append(viol)
            elif isinstance(node, ast.ImportFrom):
                if node.level > 0:
                    resolved = _resolve_relative_import(
                        rel_path, node.level, node.module, package_name
                    )
                else:
                    resolved = node.module or ""
                if not resolved:
                    continue
                viol = _check_target_import(
                    rel_posix, node.lineno, source_layer, resolved, package_name
                )
                if viol is not None:
                    violations.append(viol)
                else:
                    for alias in node.names:
                        if alias.name == "*":
                            continue
                        sub_target = f"{resolved}.{alias.name}"
                        sub_viol = _check_target_import(
                            rel_posix, node.lineno, source_layer, sub_target, package_name
                        )
                        if sub_viol is not None:
                            violations.append(sub_viol)

    return violations


def main() -> int:
    """Run architecture import boundary CLI audit."""
    parser = argparse.ArgumentParser(
        description="AST architecture dependency boundary auditor for PFETL Analytics Studio."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Optional package root directory to scan (defaults to src/pfetl_analytics_studio).",
    )
    parser.add_argument(
        "--package-name",
        type=str,
        default=PACKAGE_PREFIX,
        help="Top-level package name for internal import resolution.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output structured JSON instead of human-readable CLI report.",
    )
    args = parser.parse_args()

    violations = audit_directory(src_root=args.root, package_name=args.package_name)

    if args.json:
        print(json.dumps([v.to_dict() for v in violations], indent=2))
        return 1 if violations else 0

    print("=" * 80)
    print("AST Architecture Boundary Auditor | Scope: src/pfetl_analytics_studio")
    print("=" * 80)
    if not violations:
        print("[PASS] Zero architecture import boundary violations detected.")
        print("=" * 80)
        return 0

    for v in violations:
        print(f"  [{v.source_layer}] {v.file}:{v.line} -> {v.target_import}")
        print(f"      Rule: {v.rule} | {v.message}")
    print(f"\nTotal architecture violations: {len(violations)}")
    print("=" * 80)
    return 1


if __name__ == "__main__":
    sys.exit(main())
