"""Repository auto-discovery and optional configuration for portable automation scripts.

Discovers project root, repository name, primary Python package, source/test
paths, and Git branch defaults from ``pyproject.toml``, ``package.json``, and
``git`` without hardcoded repository assumptions. Optional overrides may be
supplied under ``[tool.quality_gate]`` in ``pyproject.toml``.
"""

from __future__ import annotations

import json
import subprocess
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class InactiveGateSpec:
    """Declarative placeholder for scheduled/future quality gates."""

    name: str
    tier: str = "Full"


@dataclass(frozen=True)
class RepoConfig:
    """Discovered repository layout and optional automation configuration."""

    repo_root: Path
    repo_name: str
    package_name: str
    src_root: Path
    src_scope: str
    tests_dir: Path | None
    has_poe: bool
    current_branch: str
    default_base_branch: str
    typing_baseline_path: Path | None
    inactive_gates: tuple[InactiveGateSpec, ...] = field(default_factory=tuple)


def find_repo_root(start: Path | None = None) -> Path:
    """Walk upward from ``start`` (or script directory) to locate repository root."""
    anchor = (start or Path(__file__).resolve().parent).resolve()
    for candidate in (anchor, *anchor.parents):
        if (candidate / "pyproject.toml").exists() or (candidate / ".git").exists():
            return candidate
    return anchor.parent if anchor.name == "scripts" else anchor


def _load_toml(path: Path) -> dict[str, object]:
    """Read a TOML file into a string-keyed dictionary, returning empty on error."""
    if not path.exists():
        return {}
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        return dict(data) if isinstance(data, dict) else {}
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def _detect_package_and_src(
    repo_root: Path,
    pyproject: dict[str, object],
    gate_cfg: dict[str, object],
) -> tuple[str, Path, str]:
    """Detect primary Python package name, filesystem path, and display scope."""
    explicit_pkg = gate_cfg.get("package_name")
    explicit_src = gate_cfg.get("src_root")
    if isinstance(explicit_src, str) and explicit_src.strip():
        src_path = (repo_root / explicit_src.strip()).resolve()
        pkg = (
            explicit_pkg.strip()
            if isinstance(explicit_pkg, str) and explicit_pkg.strip()
            else src_path.name
        )
        return pkg, src_path, explicit_src.strip().replace("\\", "/")

    tool = pyproject.get("tool")
    if isinstance(tool, dict):
        hatch = tool.get("hatch")
        if isinstance(hatch, dict):
            build = hatch.get("build")
            if isinstance(build, dict):
                targets = build.get("targets")
                if isinstance(targets, dict):
                    wheel = targets.get("wheel")
                    if isinstance(wheel, dict):
                        pkgs = wheel.get("packages")
                        if isinstance(pkgs, list) and pkgs and isinstance(pkgs[0], str):
                            rel = pkgs[0].strip().strip("/\\")
                            p = (repo_root / rel).resolve()
                            return p.name, p, rel.replace("\\", "/")

    src_dir = repo_root / "src"
    if src_dir.is_dir():
        for child in sorted(src_dir.iterdir()):
            if child.is_dir() and (child / "__init__.py").exists():
                rel = f"src/{child.name}"
                return child.name, child.resolve(), rel
        return src_dir.name, src_dir.resolve(), "src"

    for child in sorted(repo_root.iterdir()):
        if (
            child.is_dir()
            and not child.name.startswith(".")
            and child.name not in {"tests", "scripts", "docs", "outputs", "dist", "build"}
            and (child / "__init__.py").exists()
        ):
            return child.name, child.resolve(), child.name

    return repo_root.name.replace("-", "_"), repo_root.resolve(), "."


def _git_output(repo_root: Path, *args: str) -> str:
    """Run a read-only git command and return stripped stdout or empty string."""
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            return proc.stdout.strip()
    except OSError:
        pass
    return ""


def _detect_branches(repo_root: Path, gate_cfg: dict[str, object]) -> tuple[str, str]:
    """Detect current branch and default release/base branch (preferring non-current)."""
    current = _git_output(repo_root, "rev-parse", "--abbrev-ref", "HEAD") or "dev"
    cfg_base = gate_cfg.get("default_base_branch")
    if isinstance(cfg_base, str) and cfg_base.strip():
        return current, cfg_base.strip()

    sym = _git_output(repo_root, "symbolic-ref", "refs/remotes/origin/HEAD")
    sym_branch = sym.rsplit("/", 1)[-1] if sym else ""
    if sym_branch and sym_branch != current:
        return current, sym_branch

    for candidate in ("master", "main", "origin/master", "origin/main"):
        short = candidate.rsplit("/", 1)[-1]
        if short != current and _git_output(repo_root, "rev-parse", "--verify", candidate):
            return current, short
    return current, (sym_branch or "main")


def _detect_repo_name(repo_root: Path, pyproject: dict[str, object]) -> str:
    """Resolve human-readable repository name from metadata or folder name."""
    proj = pyproject.get("project")
    if isinstance(proj, dict):
        proj_name = proj.get("name")
        if isinstance(proj_name, str) and proj_name.strip():
            return proj_name.strip()

    pkg_json = repo_root / "package.json"
    if pkg_json.exists():
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                pkg_name = data.get("name")
                if isinstance(pkg_name, str) and pkg_name.strip():
                    return pkg_name.strip()
        except (OSError, json.JSONDecodeError):
            pass

    return repo_root.name


def _detect_tests_dir(
    repo_root: Path,
    pyproject: dict[str, object],
    gate_cfg: dict[str, object],
) -> Path | None:
    """Resolve primary test directory if present."""
    explicit = gate_cfg.get("tests_dir")
    if isinstance(explicit, str) and explicit.strip():
        p = (repo_root / explicit.strip()).resolve()
        return p if p.exists() else None

    tool = pyproject.get("tool")
    if isinstance(tool, dict):
        pytest_cfg = tool.get("pytest")
        if isinstance(pytest_cfg, dict):
            ini = pytest_cfg.get("ini_options")
            if isinstance(ini, dict):
                tp = ini.get("testpaths")
                if isinstance(tp, list) and tp and isinstance(tp[0], str):
                    p = (repo_root / tp[0].strip()).resolve()
                    if p.exists():
                        return p

    default_tests = repo_root / "tests"
    return default_tests.resolve() if default_tests.exists() else None


def _detect_typing_baseline(repo_root: Path, gate_cfg: dict[str, object]) -> Path | None:
    """Locate typing-debt baseline JSON if configured or present in standard locations."""
    explicit = gate_cfg.get("typing_baseline")
    if isinstance(explicit, str) and explicit.strip():
        return (repo_root / explicit.strip()).resolve()

    for rel in (
        ".planning/studio-2.0/typing-debt-baseline.json",
        ".typing-debt-baseline.json",
        "typing-debt-baseline.json",
    ):
        candidate = (repo_root / rel).resolve()
        if candidate.exists():
            return candidate
    return None


def discover_repo(repo_root: Path | None = None) -> RepoConfig:
    """Discover repository metadata, package paths, branches, and gate config."""
    root = (repo_root or find_repo_root()).resolve()
    pyproject = _load_toml(root / "pyproject.toml")

    tool = pyproject.get("tool")
    gate_cfg: dict[str, object] = {}
    has_poe = (root / "poe_tasks.toml").exists()
    if isinstance(tool, dict):
        qg = tool.get("quality_gate")
        if isinstance(qg, dict):
            gate_cfg = dict(qg)
        if "poe" in tool:
            has_poe = True

    repo_name = _detect_repo_name(root, pyproject)
    package_name, src_root, src_scope = _detect_package_and_src(root, pyproject, gate_cfg)
    tests_dir = _detect_tests_dir(root, pyproject, gate_cfg)
    current_branch, default_base_branch = _detect_branches(root, gate_cfg)
    typing_baseline_path = _detect_typing_baseline(root, gate_cfg)

    inactive_raw = gate_cfg.get("inactive_gates")
    inactive_list: list[InactiveGateSpec] = []
    if isinstance(inactive_raw, list):
        for item in inactive_raw:
            if isinstance(item, dict) and isinstance(item.get("name"), str):
                tier_val = item.get("tier")
                inactive_list.append(
                    InactiveGateSpec(
                        name=item["name"].strip(),
                        tier=tier_val.strip() if isinstance(tier_val, str) else "Full",
                    )
                )

    return RepoConfig(
        repo_root=root,
        repo_name=repo_name,
        package_name=package_name,
        src_root=src_root,
        src_scope=src_scope,
        tests_dir=tests_dir,
        has_poe=has_poe,
        current_branch=current_branch,
        default_base_branch=default_base_branch,
        typing_baseline_path=typing_baseline_path,
        inactive_gates=tuple(inactive_list),
    )


__all__ = [
    "InactiveGateSpec",
    "RepoConfig",
    "discover_repo",
    "find_repo_root",
]
