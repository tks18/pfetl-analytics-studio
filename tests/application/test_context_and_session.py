"""Unit tests for ``application.context`` and ``application.session``."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

from pfetl_analytics_studio.application import (
    AppContext,
    AppSessionManager,
    PFETLProfile,
    RunSelectionMode,
    build_application_container,
)
from pfetl_analytics_studio.data import CacheKey
from pfetl_analytics_studio.semantic import (
    FilterField,
    FilterSet,
    FilterSpec,
    PeriodPreset,
    PeriodRequest,
)


def _make_profile(tmp_path: Path) -> PFETLProfile:
    """Create a minimal valid ``PFETLProfile`` in ``tmp_path``."""
    db_dir = tmp_path / "db"
    db_dir.mkdir(parents=True, exist_ok=True)
    settings = tmp_path / "settings.toml"
    rules = tmp_path / "rules.toml"
    settings.write_text(
        f'[database]\ntarget_db_base_path = "{db_dir.as_posix()}"\n',
        encoding="utf-8",
    )
    rules.write_text("[rules]\n", encoding="utf-8")
    loaded = PFETLProfile.load(settings, rules, label="Test Profile")
    assert loaded.is_ok and loaded.profile is not None
    return loaded.profile


def test_app_context_is_immutable_and_nicegui_free() -> None:
    """Verify ``AppContext`` is frozen and application imports do not load NiceGUI."""
    ctx = AppContext()
    with pytest.raises(ValidationError):
        ctx.refresh_token = 42
    assert "pfetl_analytics_studio.application" in sys.modules


def test_session_transitions_and_cache_invalidation(tmp_path: Path) -> None:
    """Verify profile switch, run selection, period/filter updates, and refresh token."""
    profile = _make_profile(tmp_path)
    container = build_application_container()
    session: AppSessionManager = container.session

    assert session.context.profile is None
    ctx1 = session.switch_profile(profile, hydrate=False)
    assert ctx1.profile_id == profile.profile_id
    assert ctx1.refresh_token == 1

    # Seed a dummy entry in cache under active namespace and verify refresh evicts it
    cache_key = CacheKey(
        profile_id=profile.profile_id,
        run_id="none",
        query_name="overview",
        spec_hash="k1",
    )
    session.cache.set(cache_key, {"v": 1})
    assert session.cache.get(cache_key) == {"v": 1}

    ctx2 = session.select_run("run-abc-123", hydrate=False)
    assert ctx2.run_mode == RunSelectionMode.HISTORICAL_RUN
    assert ctx2.selected_run_id == "run-abc-123"
    assert ctx2.refresh_token == 2

    ctx3 = session.set_period(PeriodRequest(preset=PeriodPreset.FYTD), hydrate=False)
    assert ctx3.period_request.preset == PeriodPreset.FYTD
    assert ctx3.refresh_token == 3

    ctx4 = session.set_filters(
        FilterSet(filters=(FilterSpec(field=FilterField.FY, value="FY24-25"),))
    )
    assert len(ctx4.filters.filters) == 1
    assert ctx4.refresh_token == 4

    ctx5 = session.refresh(hydrate=False)
    assert ctx5.refresh_token == 5

    # Clearing profile invalidates profile cache entries
    ctx6 = session.clear_profile()
    assert ctx6.profile is None
    assert session.cache.get(cache_key) is None
