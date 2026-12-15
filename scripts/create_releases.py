#!/usr/bin/env python3
# ruff: noqa
# pylint: skip-file
"""Portable GitHub Release manager supporting final, alpha/beta/rc prereleases, and promotion."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts._repo_config import discover_repo

if sys.platform == "win32":
    reconfig_out = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfig_out):
        reconfig_out(encoding="utf-8", errors="replace")
    reconfig_err = getattr(sys.stderr, "reconfigure", None)
    if callable(reconfig_err):
        reconfig_err(encoding="utf-8", errors="replace")


_PRERELEASE_RE = re.compile(
    r"^v?(?P<core>\d+\.\d+\.\d+)(?:[-.]?(?P<tag>alpha|beta|rc|a|b)[.\-]?(?P<num>\d*))?$",
    re.IGNORECASE,
)


def get_project_root() -> Path:
    """Find project root dynamically using repository discovery."""
    return discover_repo().repo_root


def classify_version_channel(version: str) -> str:
    """Classify a version string into ``final``, ``alpha``, ``beta``, or ``rc``."""
    clean = version.strip().lstrip("v")
    match = _PRERELEASE_RE.match(clean)
    if not match or not match.group("tag"):
        return "final"
    tag = match.group("tag").lower()
    if tag in ("a", "alpha"):
        return "alpha"
    if tag in ("b", "beta"):
        return "beta"
    if tag == "rc":
        return "rc"
    return "final"


def base_core_version(version: str) -> str:
    """Extract ``MAJOR.MINOR.PATCH`` core version from final or prerelease strings."""
    clean = version.strip().lstrip("v")
    match = _PRERELEASE_RE.match(clean)
    if match:
        return match.group("core")
    return clean.split("-", 1)[0]


def is_prerelease_version(version: str) -> bool:
    """Return True when ``version`` represents an alpha, beta, or rc prerelease."""
    return classify_version_channel(version) != "final"


def get_existing_git_tags(repo_dir: Path) -> set[str]:
    """Fetch all git tags from repository root."""
    try:
        result = subprocess.run(
            ["git", "tag"],
            cwd=repo_dir,
            capture_output=True,
            text=True,
            check=True,
        )
        return set(result.stdout.strip().splitlines())
    except subprocess.CalledProcessError as e:
        print(f"Error fetching git tags: {e}")
        sys.exit(1)


def parse_changelog(filepath: Path) -> list[dict[str, str]]:
    """Parse ``CHANGELOG.md`` entries including final and prerelease headers."""
    content = filepath.read_text(encoding="utf-8")

    header_pattern = re.compile(
        r"^#{2,3}\s+(?:\[(?P<ver_bracket>v?\d+\.\d+\.\d+[^\s\]]*)\]|(?P<ver_plain>v?\d+\.\d+\.\d+[^\s\(]*))",
        re.MULTILINE,
    )

    matches = list(header_pattern.finditer(content))
    releases: list[dict[str, str]] = []

    for i, match in enumerate(matches):
        version = (match.group("ver_bracket") or match.group("ver_plain")).strip()
        start_idx = match.start()
        end_idx = matches[i + 1].start() if i + 1 < len(matches) else len(content)

        raw_body = content[start_idx:end_idx].strip()
        body = "## " + raw_body[4:] if raw_body.startswith("### ") else raw_body

        releases.append(
            {
                "version": version,
                "channel": classify_version_channel(version),
                "core_version": base_core_version(version),
                "body": body,
            }
        )

    return releases


def resolve_git_tag(version: str, existing_tags: set[str]) -> str | None:
    """Resolve matching git tag with or without leading ``v``."""
    clean_ver = version.lstrip("v")
    for candidate in (clean_ver, f"v{clean_ver}"):
        if candidate in existing_tags:
            return candidate
    return None


def filter_releases_by_channel(
    releases: list[dict[str, str]],
    channel: str,
) -> list[dict[str, str]]:
    """Filter parsed changelog releases by ``all``, ``final``, ``prerelease``, ``alpha``, ``beta``, or ``rc``."""
    if channel == "all":
        return releases
    if channel == "prerelease":
        return [r for r in releases if r.get("channel") in ("alpha", "beta", "rc")]
    return [r for r in releases if r.get("channel") == channel]


def build_promoted_release_notes(
    releases: list[dict[str, str]],
    final_version: str,
    *,
    from_prerelease: str | None = None,
) -> str:
    """Build release notes for promoting prerelease(s) into a final GA release."""
    core = base_core_version(final_version)
    final_entry = next(
        (r for r in releases if r["version"].lstrip("v") == core and r["channel"] == "final"),
        None,
    )
    prerelease_entries = [
        r
        for r in releases
        if r.get("core_version") == core and r.get("channel") in ("alpha", "beta", "rc")
    ]
    if from_prerelease:
        target_pre = from_prerelease.lstrip("v")
        matched = [r for r in prerelease_entries if r["version"].lstrip("v") == target_pre]
        if matched:
            prerelease_entries = matched

    if final_entry is not None:
        body = final_entry["body"]
        if from_prerelease:
            body += f"\n\n---\n> **Promoted from prerelease:** `{from_prerelease}`"
        return body

    if prerelease_entries:
        sections = [f"## [{core}] — General Availability"]
        if from_prerelease:
            sections.append(f"> Promoted to final release from `{from_prerelease}`.\n")
        for pre in prerelease_entries:
            sections.append(pre["body"])
        return "\n\n".join(sections)

    return f"## [{core}]\n\nFinal release promoted from `{from_prerelease or 'prerelease'}`."


def print_release_preview(
    tag: str,
    title: str,
    body: str,
    index: int,
    total: int,
    *,
    is_prerelease: bool = False,
) -> None:
    """Pretty-print a release preview block to stdout."""
    separator = "=" * 80
    kind_label = (
        f"PRERELEASE ({classify_version_channel(tag).upper()})"
        if is_prerelease
        else "FINAL RELEASE"
    )
    print(f"\n{separator}")
    print(f"[{index}/{total}] PREVIEW ({kind_label}): {tag}")
    print(f"{separator}")
    print(f"• Target Git Tag   : {tag}")
    print(f"• Release Title    : {title}")
    print(f"• Prerelease Flag  : {is_prerelease}")
    print("• Release Content  :\n")
    print(body)
    print(f"{separator}\n")


def publish_release(
    repo_dir: Path,
    tag: str,
    title: str,
    body: str,
    *,
    is_draft: bool = False,
    is_prerelease: bool = False,
) -> bool:
    """Create a GitHub release via ``gh release create``."""
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as f:
        f.write(body)
        temp_notes_file = f.name

    cmd = [
        "gh",
        "release",
        "create",
        tag,
        "--title",
        title,
        "--notes-file",
        temp_notes_file,
    ]
    if is_draft:
        cmd.append("--draft")
    if is_prerelease:
        cmd.append("--prerelease")

    try:
        subprocess.run(cmd, cwd=repo_dir, check=True)
        flags: list[str] = []
        if is_prerelease:
            flags.append("prerelease")
        if is_draft:
            flags.append("draft")
        suffix = f" ({', '.join(flags)})" if flags else ""
        print(f"✔ Successfully released {tag}{suffix}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✘ Failed to create release for {tag}: {e}")
        return False
    finally:
        Path(temp_notes_file).unlink(missing_ok=True)


def run_release_cli(cli_args: list[str] | None = None) -> int:
    """CLI entrypoint for changelog-driven GitHub releases, prereleases, and promotions."""
    parser = argparse.ArgumentParser(
        prog="poe release",
        description="Portable Release Manager: publish final, alpha/beta/rc prereleases, or promote prereleases",
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Execute release creation on GitHub (dry-run if omitted)",
    )
    parser.add_argument(
        "--latest",
        action="store_true",
        help="Automatically pick the most recent/top matching version from CHANGELOG.md",
    )
    parser.add_argument(
        "--single",
        type=str,
        metavar="VERSION",
        help="Target a specific version to release (e.g., --single 1.4.0rc1 or 1.4.0)",
    )
    parser.add_argument(
        "--channel",
        choices=["all", "final", "prerelease", "alpha", "beta", "rc"],
        default="all",
        help="Filter releases by channel (default: all)",
    )
    parser.add_argument(
        "--prerelease",
        action="store_true",
        help="Mark GitHub Release as prerelease (auto-detected for alpha/beta/rc versions)",
    )
    parser.add_argument(
        "--promote",
        type=str,
        metavar="FINAL_VERSION",
        default=None,
        help="Promote a prerelease series into a final GA GitHub Release (e.g., --promote 1.4.0)",
    )
    parser.add_argument(
        "--from-prerelease",
        type=str,
        metavar="PRERELEASE_TAG",
        default=None,
        help="Source prerelease tag/version being promoted to final (optional with --promote)",
    )
    parser.add_argument(
        "--draft",
        action="store_true",
        help="Create release as a Draft on GitHub (safe testing)",
    )
    parser.add_argument(
        "--preview",
        nargs="?",
        const="LATEST",
        metavar="VERSION",
        help="Preview full notes for a version or latest matching entry",
    )
    parser.add_argument(
        "--preview-all",
        action="store_true",
        help="Display the full content preview for all matching releases",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Prompt for confirmation [y/n/q/all] before publishing each tag",
    )
    parser.add_argument(
        "--file",
        type=str,
        default=None,
        help="Path to CHANGELOG.md (defaults to project root / CHANGELOG.md)",
    )

    args = parser.parse_args(cli_args)
    root_dir = get_project_root()
    changelog_path = Path(args.file) if args.file else (root_dir / "CHANGELOG.md")

    if not changelog_path.exists():
        print(f"Error: Changelog file not found at '{changelog_path.resolve()}'")
        return 1

    existing_tags = get_existing_git_tags(root_dir)
    all_releases = parse_changelog(changelog_path)

    if not all_releases:
        print(f"Error: No releases could be parsed from {changelog_path.name}.")
        return 1

    # Promote prerelease -> final GA release
    if args.promote:
        core_ver = base_core_version(args.promote)
        tag = resolve_git_tag(core_ver, existing_tags) or f"v{core_ver}"
        if tag not in existing_tags:
            print(f"[!] Warning: Final git tag '{tag}' not found locally yet.")
        title = f"Release - v{core_ver}"
        body = build_promoted_release_notes(
            all_releases,
            core_ver,
            from_prerelease=args.from_prerelease,
        )
        if not args.run:
            print_release_preview(tag, title, body, 1, 1, is_prerelease=False)
            print(
                "Pass '--run' to publish this promoted final release (combine with '--draft' to test)."
            )
            return 0
        if tag not in existing_tags:
            print(f"Error: Cannot publish promoted release because git tag '{tag}' does not exist.")
            return 1
        ok = publish_release(root_dir, tag, title, body, is_draft=args.draft, is_prerelease=False)
        return 0 if ok else 1

    releases = filter_releases_by_channel(all_releases, args.channel)
    if not releases:
        print(f"No releases matched channel '{args.channel}' in {changelog_path.name}.")
        return 1

    # 1. Preview Single / Latest Version
    if args.preview is not None or (args.latest and not args.run and not args.preview_all):
        if args.preview in (None, "LATEST") or args.latest:
            entry = releases[0]
            print(
                f"[*] Previewing latest matching version ({entry['channel']}): v{entry['version'].lstrip('v')}"
            )
        else:
            target_version = args.preview.lstrip("v")
            matched_entry = next(
                (r for r in releases if r["version"].lstrip("v") == target_version), None
            )
            if matched_entry is None:
                print(f"Version '{args.preview}' not found in {changelog_path.name}.")
                return 1
            entry = matched_entry

        tag = (
            resolve_git_tag(entry["version"], existing_tags)
            or f"{entry['version']} (TAG NOT IN GIT)"
        )
        title = f"Release - v{entry['version'].lstrip('v')}"
        is_pre = bool(args.prerelease or is_prerelease_version(entry["version"]))
        print_release_preview(tag, title, entry["body"], 1, 1, is_prerelease=is_pre)
        return 0

    # 2. Preview All
    if args.preview_all:
        for idx, rel in enumerate(releases, 1):
            tag = (
                resolve_git_tag(rel["version"], existing_tags)
                or f"{rel['version']} (TAG NOT IN GIT)"
            )
            title = f"Release - v{rel['version'].lstrip('v')}"
            is_pre = bool(args.prerelease or is_prerelease_version(rel["version"]))
            print_release_preview(tag, title, rel["body"], idx, len(releases), is_prerelease=is_pre)
        return 0

    # 3. Handle --latest / --single for publishing
    if args.latest:
        latest_entry = releases[0]
        print(
            f"[*] Selected latest matching version ({latest_entry['channel']}): v{latest_entry['version'].lstrip('v')}"
        )
        releases = [latest_entry]
    elif args.single:
        target = args.single.lstrip("v")
        releases = [r for r in releases if r["version"].lstrip("v") == target]
        if not releases:
            print(f"Version '{args.single}' not found in {changelog_path.name}.")
            return 1

    valid_releases: list[tuple[str, dict[str, str]]] = []
    for rel in releases:
        resolved_tag = resolve_git_tag(rel["version"], existing_tags)
        if resolved_tag:
            valid_releases.append((resolved_tag, rel))
        else:
            print(f"[!] Warning: Git tag for version '{rel['version']}' not found. Skipping.")

    total_valid = len(valid_releases)
    if total_valid == 0:
        print("No matching git tags found to release.")
        return 0

    # Dry-Run Summary
    if not args.run:
        print(f"\n[DRY RUN] Found {total_valid} release(s) ready in {changelog_path.name}:")
        for idx, (tag, rel) in enumerate(valid_releases, 1):
            is_pre = bool(args.prerelease or is_prerelease_version(rel["version"]))
            chan = rel.get("channel", "final").upper()
            title = f"Release - v{rel['version'].lstrip('v')}"
            first_line = rel["body"].splitlines()[0] if rel["body"] else ""
            print(
                f"[{idx:02d}/{total_valid:02d}] Tag: {tag:<14} | Channel: {chan:<6} | Title: {title:<24} | Starts: {first_line[:35]}..."
            )
        print(
            "\nPass '--run' to publish. Combine with '--draft' to test or '--prerelease' to mark prerelease."
        )
        return 0

    # Publish Execution
    for idx, (tag, rel) in enumerate(valid_releases, 1):
        title = f"Release - v{rel['version'].lstrip('v')}"
        body = rel["body"]
        is_pre = bool(args.prerelease or is_prerelease_version(rel["version"]))

        if args.interactive:
            print_release_preview(tag, title, body, idx, total_valid, is_prerelease=is_pre)
            choice = input(f"Publish release for tag '{tag}'? [y/n/q/all]: ").strip().lower()
            if choice == "q":
                break
            if choice == "n":
                continue
            if choice == "all":
                args.interactive = False

        print(
            f"Publishing release [{idx}/{total_valid}] -> Tag '{tag}', Title '{title}', Prerelease={is_pre}..."
        )
        publish_release(root_dir, tag, title, body, is_draft=args.draft, is_prerelease=is_pre)

    return 0


if __name__ == "__main__":
    sys.exit(run_release_cli())
