"""Unit tests for ``application.navigation`` and ``application.routing``."""

from __future__ import annotations

import pytest

from pfetl_analytics_studio.application import (
    NAV_ROUTES,
    ROUTE_FILTER_SCOPE,
    ROUTES_BY_ID,
    AppContext,
    AppSessionManager,
    PageRegistry,
)


def test_nine_stable_routes_and_paths_preserved() -> None:
    """Ensure all nine canonical routes and paths remain registered verbatim."""
    expected = [
        ("overview", "/overview", True),
        ("household", "/household", True),
        ("wealth", "/wealth", True),
        ("investments", "/investments", True),
        ("tax", "/tax", True),
        ("fire", "/fire", True),
        ("operations", "/operations", False),
        ("explorer", "/explorer", True),
        ("reports", "/reports", True),
    ]
    actual = [(r.route_id, r.path, r.requires_warehouse) for r in NAV_ROUTES]
    assert actual == expected
    assert set(ROUTES_BY_ID.keys()) == {r_id for r_id, _, _ in expected}
    assert set(ROUTE_FILTER_SCOPE.keys()) == {r_id for r_id, _, _ in expected}


def test_page_registry_binds_and_rejects_unknown_routes() -> None:
    """Verify ``PageRegistry`` accepts valid routes and rejects unknown route IDs."""
    registry = PageRegistry()

    def _dummy(_ctx: AppContext, _session: AppSessionManager) -> None:
        return None

    registry.register("overview", _dummy)
    assert registry.has("overview")
    assert registry.get("overview") is _dummy
    assert registry.registered_route_ids() == ("overview",)

    with pytest.raises(KeyError, match="Unknown route ID"):
        registry.register("nonexistent", _dummy)
    with pytest.raises(KeyError, match="No page renderer registered"):
        registry.get("household")
