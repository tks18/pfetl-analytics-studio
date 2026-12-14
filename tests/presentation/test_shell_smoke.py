"""Smoke tests for ``presentation.shell`` and ``presentation.pages``."""

from __future__ import annotations

from pfetl_analytics_studio.application import NAV_ROUTES, ProfileDriftStatus
from pfetl_analytics_studio.data import CompatibilityStatus
from pfetl_analytics_studio.presentation.pages.registry import create_default_page_registry
from pfetl_analytics_studio.presentation.shell.diagnostics import compat_tone, drift_tone
from pfetl_analytics_studio.ui import BadgeTone


def test_default_page_registry_covers_all_nine_routes() -> None:
    """Confirm all nine navigation routes have mounted page renderers."""
    registry = create_default_page_registry()
    assert registry.registered_route_ids() == tuple(r.route_id for r in NAV_ROUTES)


def test_diagnostics_tone_mappings() -> None:
    """Verify drift and compatibility statuses map to expected badge tones."""
    assert drift_tone(ProfileDriftStatus.MATCH) == BadgeTone.SUCCESS
    assert drift_tone(ProfileDriftStatus.DRIFTED) == BadgeTone.WARNING
    assert compat_tone(CompatibilityStatus.COMPATIBLE) == BadgeTone.SUCCESS
    assert compat_tone(CompatibilityStatus.DEGRADED) == BadgeTone.WARNING
    assert compat_tone(CompatibilityStatus.INCOMPATIBLE) == BadgeTone.ERROR
