"""Compatibility shim re-exporting ``runtime.tray`` host utilities."""

from __future__ import annotations

from pfetl_analytics_studio.runtime.tray import (
    StudioTrayController,
    default_runtime_file,
    load_tray_icon_image,
    run_tray,
    studio_data_dir,
)

__all__ = [
    "StudioTrayController",
    "default_runtime_file",
    "load_tray_icon_image",
    "run_tray",
    "studio_data_dir",
]
