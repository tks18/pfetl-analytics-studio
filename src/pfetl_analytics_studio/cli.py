"""Command-line interface for PFETL Analytics Studio.

Keeps argument parsing, `--help`, and `--version` lightweight by deferring heavy
server, tray, UI, and analytical imports until an execution mode is chosen.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pfetl_analytics_studio import __version__

if TYPE_CHECKING:
    from pfetl_analytics_studio.server import StudioServerConfig

__all__ = [
    "ALLOWED_LOOPBACKS",  # noqa: F822  # pyright: ignore[reportUnsupportedDunderAll]  # pylint: disable=undefined-all-variable
    "main",
    "main_server",
    "main_tray",
    "validate_loopback_host",  # noqa: F822  # pyright: ignore[reportUnsupportedDunderAll]  # pylint: disable=undefined-all-variable
]


def __getattr__(name: str) -> Any:
    """Lazily re-export loopback helpers from `server` without eager startup imports."""
    if name == "ALLOWED_LOOPBACKS":
        from pfetl_analytics_studio.server import ALLOWED_LOOPBACKS  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

        return ALLOWED_LOOPBACKS
    if name == "validate_loopback_host":
        from pfetl_analytics_studio.server import validate_loopback_host  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

        return validate_loopback_host
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def _ensure_stdio_streams() -> None:
    """Ensure standard output streams are writable in windowed executable builds."""
    # pylint: disable=consider-using-with
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")


def _parse_namespace(args: list[str] | None = None) -> argparse.Namespace:
    """Parse raw CLI options without importing server, tray, or UI dependencies."""
    parser = argparse.ArgumentParser(
        prog="pfetl-studio",
        description="PFETL Analytics Studio — Local-First Analytical Console",
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Run headless/direct server mode in the current process instead of the tray host",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host address to bind (must be loopback, default: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8080,
        help="Port to listen on (default: 8080; pass 0 with --auto-port for automatic)",
    )
    parser.add_argument(
        "--auto-port",
        action="store_true",
        help="Prefer 8080 and automatically fall back to a free loopback port if occupied",
    )
    parser.add_argument(
        "--settings",
        type=str,
        default=None,
        help="Path to PFETL Settings TOML configuration file",
    )
    parser.add_argument(
        "--rules",
        type=str,
        default=None,
        help="Path to PFETL FinancialRules TOML configuration file",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not automatically open browser on startup",
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload on code change (development only)",
    )
    parser.add_argument(
        "--runtime-file",
        type=str,
        default=None,
        help="Optional atomic JSON runtime metadata output path for process orchestration",
    )
    parser.add_argument(
        "--version",
        "-v",
        action="version",
        version=f"pfetl-analytics-studio {__version__}",
    )
    return parser.parse_args(args)


def _parse_config(args: list[str] | None = None) -> tuple[StudioServerConfig, bool]:
    """Parse CLI arguments into `(StudioServerConfig, cli_mode)` lazily."""
    parsed = _parse_namespace(args)
    from pfetl_analytics_studio.server import StudioServerConfig  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

    req_port: int | None = None if (parsed.auto_port or parsed.port == 0) else int(parsed.port)
    config = StudioServerConfig(
        host=str(parsed.host),
        port=req_port,
        settings_path=Path(parsed.settings) if parsed.settings else None,
        rules_path=Path(parsed.rules) if parsed.rules else None,
        open_browser=not parsed.no_browser,
        reload=bool(parsed.reload),
        runtime_file=Path(parsed.runtime_file) if parsed.runtime_file else None,
    )
    return config, bool(parsed.cli)


def main(args: list[str] | None = None) -> int:
    """Launch the tray host by default, or direct server when `--cli` is supplied."""
    _ensure_stdio_streams()
    config, cli_mode = _parse_config(args)
    if cli_mode:
        from pfetl_analytics_studio.server import run_server  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

        return run_server(config)
    from pfetl_analytics_studio.tray import run_tray  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

    return run_tray(config, open_browser_on_start=config.open_browser)


def main_server(args: list[str] | None = None) -> int:
    """Direct server entrypoint (`pfetl-studio-server`)."""
    _ensure_stdio_streams()
    config, _ = _parse_config(args)
    from pfetl_analytics_studio.server import run_server  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

    return run_server(config)


def main_tray(args: list[str] | None = None) -> int:
    """GUI tray entrypoint (`pfetl-studio-tray`)."""
    _ensure_stdio_streams()
    config, _ = _parse_config(args)
    from pfetl_analytics_studio.tray import run_tray  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

    return run_tray(config, open_browser_on_start=config.open_browser)


if __name__ in {"__main__", "__mp_main__"}:
    sys.exit(main())
