"""Pytest fixtures and configuration for PFETL Analytics Studio tests."""

from __future__ import annotations

import io
import shutil
from collections.abc import Generator
from pathlib import Path

import pytest
from PIL import Image

from pfetl_analytics_studio.profile import PFETLProfile
from pfetl_analytics_studio.reports import exporters
from pfetl_analytics_studio.state import StudioStateStore
from tests.fixtures.build_fixture_databases import (
    create_full_atlas_databases,
    create_test_databases,
    seed_overview_gold_tables,
)


@pytest.fixture
def fixtures_dir() -> Path:
    """Return path to tests/fixtures directory."""
    return Path(__file__).parent / "fixtures"


@pytest.fixture
def valid_settings_path(fixtures_dir: Path) -> Path:
    """Return path to canonical valid_settings.toml fixture."""
    return fixtures_dir / "profiles" / "valid_settings.toml"


@pytest.fixture
def valid_rules_path(fixtures_dir: Path) -> Path:
    """Return path to canonical valid_rules.toml fixture."""
    return fixtures_dir / "profiles" / "valid_rules.toml"


@pytest.fixture
def temp_state_store(tmp_path: Path) -> Generator[StudioStateStore]:
    """Provide an isolated StudioStateStore instance backed by temporary sqlite db."""
    db_path = tmp_path / "test_studio.sqlite"
    store = StudioStateStore(db_path=db_path)
    try:
        yield store
    finally:
        store.close()


@pytest.fixture
def profile_with_databases(tmp_path: Path) -> PFETLProfile:
    """Provide a PFETLProfile bound to real hermetic DuckDB and SQLite test databases."""
    base_dir = tmp_path / "outputs"
    duckdb_path, cp_path = create_test_databases(base_dir)

    settings_file = tmp_path / "settings.toml"
    settings_file.write_text(
        f"""
[database]
target_db_base_path = "{base_dir.as_posix()}"
target_db_name = "{duckdb_path.name}"
raw_document_store_name = "{cp_path.name}"
disable_file_discoverer = false

[observability]
logs_directory = "logs/runs"
""",
        encoding="utf-8",
    )

    rules_file = tmp_path / "financial_rules.toml"
    rules_file.write_text('DEFAULT_CURRENCY_ID = "INR_INR"\n', encoding="utf-8")

    load_res = PFETLProfile.load(settings_file, rules_file, label="Hermetic Test Profile")
    assert load_res.profile is not None
    return load_res.profile


def clone_profile_from_template(
    template_dbs: tuple[Path, Path],
    tmp_path: Path,
    *,
    label: str = "Test Profile",
    subdir: str = "outputs",
) -> PFETLProfile:
    """Clone pre-built DuckDB and Control Plane DBs into `tmp_path` and load a PFETLProfile."""
    src_duck, src_cp = template_dbs
    base_dir = tmp_path / subdir
    base_dir.mkdir(parents=True, exist_ok=True)
    duckdb_path = base_dir / src_duck.name
    cp_path = base_dir / src_cp.name
    shutil.copy2(src_duck, duckdb_path)
    shutil.copy2(src_cp, cp_path)

    settings_file = tmp_path / "settings.toml"
    settings_file.write_text(
        f"""
[database]
target_db_base_path = "{base_dir.as_posix()}"
target_db_name = "{duckdb_path.name}"
raw_document_store_name = "{cp_path.name}"
disable_file_discoverer = false

[observability]
logs_directory = "logs/runs"
""",
        encoding="utf-8",
    )

    rules_file = tmp_path / "financial_rules.toml"
    rules_file.write_text('DEFAULT_CURRENCY_ID = "INR_INR"\n', encoding="utf-8")

    load_res = PFETLProfile.load(settings_file, rules_file, label=label)
    assert load_res.profile is not None
    return load_res.profile


@pytest.fixture(scope="session")
def _full_atlas_template_dbs(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    """Build the 82-surface synthetic DuckDB and Control Plane once per pytest session."""
    base_dir = tmp_path_factory.mktemp("full_atlas_template")
    return create_full_atlas_databases(base_dir)


@pytest.fixture(scope="session")
def full_atlas_template_dbs(
    _full_atlas_template_dbs: tuple[Path, Path],
) -> tuple[Path, Path]:
    """Public session-scoped alias for the 82-surface template database pair."""
    return _full_atlas_template_dbs


@pytest.fixture
def profile_with_full_atlas(
    _full_atlas_template_dbs: tuple[Path, Path],
    tmp_path: Path,
) -> PFETLProfile:
    """Provide a PFETLProfile backed by all 82 synthetic surfaces, snapshots, and logs."""
    return clone_profile_from_template(
        _full_atlas_template_dbs,
        tmp_path,
        label="Full 82-Surface Test Profile",
        subdir="full_outputs",
    )


@pytest.fixture(scope="session")
def _seeded_overview_template_dbs(
    _full_atlas_template_dbs: tuple[Path, Path],
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[Path, Path]:
    """Clone the 82-surface template and run `seed_overview_gold_tables` once per session."""
    src_duck, src_cp = _full_atlas_template_dbs
    base_dir = tmp_path_factory.mktemp("seeded_overview_template")
    duckdb_path = base_dir / src_duck.name
    cp_path = base_dir / src_cp.name
    shutil.copy2(src_duck, duckdb_path)
    shutil.copy2(src_cp, cp_path)
    seed_overview_gold_tables(duckdb_path)
    return duckdb_path, cp_path


@pytest.fixture(scope="session")
def seeded_overview_template_dbs(
    _seeded_overview_template_dbs: tuple[Path, Path],
) -> tuple[Path, Path]:
    """Public session-scoped alias for the seeded Overview template database pair."""
    return _seeded_overview_template_dbs


@pytest.fixture
def profile_with_seeded_overview(
    _seeded_overview_template_dbs: tuple[Path, Path],
    tmp_path: Path,
) -> PFETLProfile:
    """Provide a PFETLProfile pre-seeded with `seed_overview_gold_tables` via fast file copy."""
    return clone_profile_from_template(
        _seeded_overview_template_dbs,
        tmp_path,
        label="Seeded Overview Test Profile",
        subdir="seeded_outputs",
    )


def _make_stub_png_bytes() -> bytes:
    buf = io.BytesIO()
    img = Image.effect_noise((320, 160), 64.0).convert("RGB")
    img.save(buf, format="PNG")
    return buf.getvalue()


_STUB_PNG_BYTES: bytes = _make_stub_png_bytes()


@pytest.fixture
def fast_chart_png(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stub Kaleido chart rasterization with a valid 160x80 PNG for bulk export matrix tests."""

    def _stub_render(
        figure_dict: dict[str, object],
        *,
        image_format: str = "png",
        width: int = 1100,
        height: int = 560,
        scale: float = 2.0,
    ) -> bytes:
        del figure_dict, width, height, scale
        if image_format == "svg":
            return b'<svg xmlns="http://www.w3.org/2000/svg" width="160" height="80"></svg>'
        return _STUB_PNG_BYTES

    monkeypatch.setattr(exporters, "render_chart_image_bytes", _stub_render)
