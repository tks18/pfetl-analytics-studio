"""Unit tests for PFETLProfile loading, path resolution, and immutability."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
from pydantic import ValidationError

from pfetl_analytics_studio.profile import (
    PFETLProfile,
    ProfileDriftStatus,
    ProfileLoadErrorCode,
)


def _compute_file_sha256(path: Path) -> str:
    """Calculate SHA-256 hash of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_valid_profile_resolution(valid_settings_path: Path, valid_rules_path: Path) -> None:
    """Verify clean resolution of valid Settings and Rules TOML files."""
    result = PFETLProfile.load(valid_settings_path, valid_rules_path)
    assert result.is_ok
    assert result.error is None
    assert result.profile is not None

    profile = result.profile
    assert len(profile.profile_id) == 16
    assert profile.label == "valid_settings"
    assert profile.settings_path == valid_settings_path.resolve()
    assert profile.rules_path == valid_rules_path.resolve()
    assert profile.duckdb_path.name == "Personal_Finance_DB.duckdb"
    assert profile.control_plane_path.name == "Personal_Finance_DB_Raw_Store.sqlite"
    assert profile.lock_path.name == "pipeline.lock"
    assert profile.logs_path is not None
    assert "logs" in str(profile.logs_path)
    assert profile.drift_status == ProfileDriftStatus.MATCH
    assert profile.drift_details == []


def test_profile_model_frozen_immutability(
    valid_settings_path: Path, valid_rules_path: Path
) -> None:
    """Verify that PFETLProfile is strictly immutable and rejects attribute assignment."""
    result = PFETLProfile.load(valid_settings_path, valid_rules_path)
    assert result.profile is not None
    profile = result.profile

    with pytest.raises(ValidationError):
        profile.label = "Attempted Mutation"


def test_deterministic_profile_id(valid_settings_path: Path, valid_rules_path: Path) -> None:
    """Verify that profile ID calculation is deterministic across call styles and casings."""
    id1 = PFETLProfile.compute_profile_id(valid_settings_path, valid_rules_path)
    id2 = PFETLProfile.compute_profile_id(
        Path(str(valid_settings_path)), Path(str(valid_rules_path))
    )
    assert id1 == id2
    assert len(id1) == 16


def test_missing_settings_file(valid_rules_path: Path, tmp_path: Path) -> None:
    """Verify typed error code when Settings file does not exist."""
    missing_settings = tmp_path / "non_existent_settings.toml"
    result = PFETLProfile.load(missing_settings, valid_rules_path)
    assert not result.is_ok
    assert result.profile is None
    assert result.error is not None
    assert result.error.code == ProfileLoadErrorCode.FILE_NOT_FOUND
    assert "Settings configuration file not found" in result.error.message


def test_missing_rules_file(valid_settings_path: Path, tmp_path: Path) -> None:
    """Verify typed error code when FinancialRules file does not exist."""
    missing_rules = tmp_path / "non_existent_rules.toml"
    result = PFETLProfile.load(valid_settings_path, missing_rules)
    assert not result.is_ok
    assert result.profile is None
    assert result.error is not None
    assert result.error.code == ProfileLoadErrorCode.FILE_NOT_FOUND
    assert "Financial rules configuration file not found" in result.error.message


def test_malformed_settings_toml(fixtures_dir: Path, valid_rules_path: Path) -> None:
    """Verify typed error code when Settings file has syntax errors."""
    malformed_path = fixtures_dir / "profiles" / "malformed.toml"
    result = PFETLProfile.load(malformed_path, valid_rules_path)
    assert not result.is_ok
    assert result.profile is None
    assert result.error is not None
    assert result.error.code == ProfileLoadErrorCode.MALFORMED_TOML
    assert "Malformed Settings TOML" in result.error.message


def test_missing_database_section(fixtures_dir: Path, valid_rules_path: Path) -> None:
    """Verify typed error code when Settings file lacks [database] section."""
    missing_db_path = fixtures_dir / "profiles" / "missing_db.toml"
    result = PFETLProfile.load(missing_db_path, valid_rules_path)
    assert not result.is_ok
    assert result.profile is None
    assert result.error is not None
    assert result.error.code == ProfileLoadErrorCode.MISSING_DATABASE_SETTINGS
    assert "Missing required [database] section" in result.error.message


def test_relative_logs_directory_resolution(
    valid_settings_path: Path, valid_rules_path: Path
) -> None:
    """Verify relative logs_directory is resolved against target_db_base_path."""
    res = PFETLProfile.load(valid_settings_path, valid_rules_path)
    assert res.profile is not None
    assert res.profile.logs_path is not None
    expected_logs = res.profile.target_db_base_path / "logs" / "runs"
    assert res.profile.logs_path == expected_logs


def test_toml_immutability_guarantee(valid_settings_path: Path, valid_rules_path: Path) -> None:
    """Verify Studio strictly reads TOML files and preserves exact byte identities."""
    settings_before = _compute_file_sha256(valid_settings_path)
    rules_before = _compute_file_sha256(valid_rules_path)

    # Perform multiple load operations
    for _ in range(3):
        res = PFETLProfile.load(valid_settings_path, valid_rules_path)
        assert res.is_ok

    settings_after = _compute_file_sha256(valid_settings_path)
    rules_after = _compute_file_sha256(valid_rules_path)

    assert settings_before == settings_after, "Settings file was modified by Studio!"
    assert rules_before == rules_after, "FinancialRules file was modified by Studio!"


def test_relative_profile_is_cwd_independent(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify relative target_db_base_path anchors to settings parent across working directories."""
    cfg_dir = tmp_path / "profile with spaces"
    cfg_dir.mkdir(parents=True)
    db_dir = cfg_dir / "warehouse outputs"
    db_dir.mkdir()
    settings_file = cfg_dir / "settings.toml"
    rules_file = cfg_dir / "rules.toml"
    settings_file.write_text(
        '[database]\n'
        'target_db_base_path = "warehouse outputs"\n'
        'target_db_name = "Custom_DB.duckdb"\n'
        'raw_document_store_name = "Custom_CP.sqlite"\n'
        '[observability]\n'
        'logs_directory = "logs/runs"\n',
        encoding="utf-8",
    )
    rules_file.write_text('DEFAULT_CURRENCY_ID = "INR_INR"\n', encoding="utf-8")

    alt_cwd_a = tmp_path / "launch_a"
    alt_cwd_b = tmp_path / "launch_b"
    alt_cwd_a.mkdir()
    alt_cwd_b.mkdir()

    monkeypatch.chdir(alt_cwd_a)
    res_a = PFETLProfile.load(settings_file, rules_file)
    monkeypatch.chdir(alt_cwd_b)
    res_b = PFETLProfile.load(settings_file, rules_file)

    assert res_a.is_ok and res_b.is_ok
    assert res_a.profile is not None and res_b.profile is not None
    assert res_a.profile.target_db_base_path == db_dir.resolve()
    assert res_a.profile.target_db_base_path == res_b.profile.target_db_base_path
    assert res_a.profile.duckdb_path == (db_dir / "Custom_DB.duckdb").resolve()
    assert res_a.profile.control_plane_path == (db_dir / "Custom_CP.sqlite").resolve()
    assert res_a.profile.lock_path == (db_dir / "pipeline.lock").resolve()
    assert res_a.profile.logs_path == (db_dir / "logs" / "runs").resolve()


def test_ambiguous_relative_database_path_rejected(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify load stops with both candidate paths when anchored and CWD DB directories exist."""
    cfg_dir = tmp_path / "cfg"
    cwd_dir = tmp_path / "other_cwd"
    anchored_db_dir = cfg_dir / "outputs"
    legacy_db_dir = cwd_dir / "outputs"
    for d in (anchored_db_dir, legacy_db_dir):
        d.mkdir(parents=True)
        (d / "Personal_Finance_DB.duckdb").write_bytes(b"placeholder")

    settings_file = cfg_dir / "settings.toml"
    rules_file = cfg_dir / "rules.toml"
    settings_file.write_text(
        '[database]\ntarget_db_base_path = "outputs"\n',
        encoding="utf-8",
    )
    rules_file.write_text('DEFAULT_CURRENCY_ID = "INR_INR"\n', encoding="utf-8")

    monkeypatch.chdir(cwd_dir)
    res = PFETLProfile.load(settings_file, rules_file)
    assert not res.is_ok
    assert res.error is not None
    assert res.error.code == ProfileLoadErrorCode.AMBIGUOUS_DATABASE_PATH
    assert str(anchored_db_dir.resolve()) in res.error.message
    assert str(legacy_db_dir.resolve()) in res.error.message
