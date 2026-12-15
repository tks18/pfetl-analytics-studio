"""Direct unit tests for the five ``persistence.repositories`` classes."""

from __future__ import annotations

from pathlib import Path

import pytest

from pfetl_analytics_studio.application import PFETLProfile
from pfetl_analytics_studio.persistence import (
    PreferencesRepository,
    ProfilesRepository,
    ReportDefinitionsRepository,
    ReportRunsRepository,
    SavedViewKind,
    SavedViewsRepository,
    SqlDatasource,
    StudioDatabase,
    apply_migrations,
)


def _make_profile(tmp_path: Path, name: str = "main") -> PFETLProfile:
    """Create a minimal valid ``PFETLProfile`` fixture."""
    base = tmp_path / name
    (base / "db").mkdir(parents=True, exist_ok=True)
    settings = base / "settings.toml"
    rules = base / "rules.toml"
    settings.write_text(
        f'[database]\ntarget_db_base_path = "{(base / "db").as_posix()}"\n',
        encoding="utf-8",
    )
    rules.write_text("[rules]\n", encoding="utf-8")
    res = PFETLProfile.load(settings, rules, label=f"Profile {name}")
    assert res.is_ok and res.profile is not None
    return res.profile


def test_all_five_repositories_end_to_end(tmp_path: Path) -> None:
    """Exercise Profiles, Preferences, SavedViews, ReportDefinitions, and ReportRuns repos."""
    db_path = tmp_path / "repos.sqlite"
    p1 = _make_profile(tmp_path, "p1")

    with StudioDatabase(db_path) as db:
        apply_migrations(db)

        profiles = ProfilesRepository(db)
        prefs = PreferencesRepository(db)
        views = SavedViewsRepository(db, prefs)
        reports = ReportDefinitionsRepository(db)
        runs = ReportRunsRepository(db)

        # Profiles
        profiles.save_profile(p1, label="Primary", is_pinned=True)
        assert profiles.get_recent_profiles()[0].is_pinned is True
        profiles.rename_profile(p1.profile_id, "Renamed")
        assert profiles.get_recent_profiles()[0].label == "Renamed"
        with pytest.raises(ValueError, match="cannot be empty"):
            profiles.rename_profile(p1.profile_id, "   ")

        # Preferences
        assert prefs.get_preference("missing", "fallback") == "fallback"
        prefs.set_preference("compact", "true")
        assert prefs.get_preference("compact") == "true"
        prefs.delete_preference("compact")
        assert prefs.get_preference("compact") is None

        # Saved Views
        v = views.create_saved_view(
            p1.profile_id,
            "My SQL",
            SavedViewKind.SQL,
            datasource=SqlDatasource.DUCKDB,
            sql_text="SELECT 1",
        )
        assert views.get_saved_view(v.view_id) is not None
        assert len(views.list_saved_views(p1.profile_id, kind=SavedViewKind.SQL)) == 1
        updated = views.update_saved_view(v.view_id, description="Updated")
        assert updated.description == "Updated"
        views.delete_saved_view(v.view_id)
        assert views.get_saved_view(v.view_id) is None

        # Report Definitions & Report Runs
        rep = reports.save_report_definition(
            p1.profile_id, "Monthly Pack", '{"name":"Monthly Pack"}'
        )
        renamed = reports.rename_report_definition(rep.report_id, "Monthly Executive")
        assert renamed.name == "Monthly Executive"
        assert len(reports.list_report_definitions(p1.profile_id)) == 1

        run = runs.record_report_run(
            rep.report_id,
            "pfetl-run-99",
            '{"preset":"fytd"}',
            "pdf",
            output_path="out/monthly.pdf",
        )
        assert run.pfetl_run_id == "pfetl-run-99"
        assert len(runs.list_report_runs(report_id=rep.report_id)) == 1
        reports.delete_report_definition(rep.report_id)
        # Report runs history preserved after definition deletion
        assert len(runs.list_report_runs(report_id=rep.report_id)) == 1
