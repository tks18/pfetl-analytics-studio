"""Compatibility shim re-exporting ``runtime.cli`` entrypoints."""

from __future__ import annotations

import sys

from pfetl_analytics_studio.runtime.cli import (
    ALLOWED_LOOPBACKS,
    main,
    main_server,
    main_tray,
    parse_config,
    validate_loopback_host,
)

_parse_config = parse_config

__all__ = [
    "ALLOWED_LOOPBACKS",
    "_parse_config",
    "main",
    "main_server",
    "main_tray",
    "parse_config",
    "validate_loopback_host",
]

if __name__ == "__main__":
    sys.exit(main())
