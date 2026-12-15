"""Repository for persisted Guided and SQL saved views in ``studio.sqlite``.

Owned tables: ``saved_views`` (with starter-seeding flag in ``app_preferences``).
Serialization: JSON-encoded ``context_json`` and ``spec_json`` validated via
``narrow_json_object``; rejects malformed persisted JSON payloads explicitly.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import UTC, datetime

from pfetl_analytics_studio.contracts.json import JsonObject
from pfetl_analytics_studio.contracts.narrowing import narrow_json_object
from pfetl_analytics_studio.persistence.database import StudioDatabase
from pfetl_analytics_studio.persistence.errors import (
    MalformedPersistedPayloadError,
    PersistenceIntegrityError,
)
from pfetl_analytics_studio.persistence.models import (
    SavedViewDefinition,
    SavedViewKind,
    SqlDatasource,
)
from pfetl_analytics_studio.persistence.repositories.preferences import PreferencesRepository

_DEFAULT_SQL_STARTERS: tuple[tuple[str, str, str, SqlDatasource, str], ...] = (
    (
        "Net Worth & Savings Attribution",
        "Wealth",
        "Monthly market net worth, assets, liabilities, income, expense, and market return flow.",
        SqlDatasource.DUCKDB,
        (
            'SELECT "MONTH_END_DATE", "Total_Net_Worth_Market", "Total_Assets_Market",\n'
            '       "Total_Liabilities", "Total_Income", "Total_Expense",\n'
            '       "Net_Savings_Flow", "Market_Return_Flow"\n'
            'FROM "gold"."core_monthly_fact"\n'
            'ORDER BY "MONTH_END_DATE" DESC'
        ),
    ),
    (
        "Cashflow Efficiency & Resilience",
        "Household",
        "Savings rate, core expense share, investment rate, emergency coverage, and debt ratio.",
        SqlDatasource.DUCKDB,
        (
            'SELECT "YEAR_MONTH", "Savings_Rate_Pct", "Core_Expense_Share_Pct",\n'
            '       "Investment_Rate_Pct", "Emergency_Fund_Coverage", "Debt_to_Asset_Ratio"\n'
            'FROM "gold"."cashflow_efficiency_analytics"\n'
            'ORDER BY "MONTH_END_DATE" DESC'
        ),
    ),
    (
        "FIRE Trajectory & Runway (P50)",
        "FIRE",
        "FI coverage %, Target/Lean/Coast FI corpora, median months to FI, and portfolio runway.",
        SqlDatasource.DUCKDB,
        (
            'SELECT "YEAR_MONTH", "Current_FI_Coverage_Pct", "Target_FI_Today",\n'
            '       "Lean_FI_Today", "Coast_FI_Today", "Months_To_FI_Base_P50",\n'
            '       "Runway_Months_Base_P50"\n'
            'FROM "gold"."wealth_fire_analytics"\n'
            'ORDER BY "MONTH_END_DATE" DESC'
        ),
    ),
    (
        "Top Alpha ISINs (Latest Close)",
        "Investments",
        "Latest closing-date ISIN XIRR vs Benchmark XIRR, Active Return, and FX XIRR impact.",
        SqlDatasource.DUCKDB,
        (
            'SELECT "Closing_Date", "ISIN", "Total_Invested_Value", "Total_Current_Value",\n'
            '       "Unrealized_PL", "XIRR", "BM_XIRR", "Active_Return", "FX_XIRR_Impact"\n'
            'FROM "gold"."investment_by_isin"\n'
            'WHERE "Closing_Date" = (SELECT MAX("Closing_Date") FROM "gold"."investment_by_isin")\n'
            'ORDER BY "Active_Return" DESC'
        ),
    ),
    (
        "Tax-Loss Harvesting Lots (88-Col)",
        "Tax",
        "Open lots with unrealized losses, days to LTCG, and harvest recommendations.",
        SqlDatasource.DUCKDB,
        (
            'SELECT "Lot_ID", "ISIN", "Buy_Date", "Quantity", "Buy_Value",\n'
            '       "Close_Value", "Unrealized_Loss", "Days_To_LTCG", "Harvest_Recommendation"\n'
            'FROM "silver"."fact_investment_lot_analytics"\n'
            'WHERE "Closing_Date" = (SELECT MAX("Closing_Date") FROM "silver"."fact_investment_lot_analytics")\n'
            '  AND "Unrealized_Loss" < 0\n'
            'ORDER BY "Unrealized_Loss" ASC'
        ),
    ),
    (
        "Budget Variance & Runway",
        "Household",
        "Actual core/non-core expense vs budget target and zero-income runway months.",
        SqlDatasource.DUCKDB,
        (
            'SELECT "YEAR_MONTH", "Total_Income", "Actual_Core_Expense",\n'
            '       "Actual_NonCore_Expense", "Budget_Total_Expense_Target",\n'
            '       "Zero_Income_Runway_Months"\n'
            'FROM "gold"."forecast_budget_variance"\n'
            'ORDER BY "MONTH_END_DATE" DESC'
        ),
    ),
    (
        "Tax Events Summary by Source",
        "Tax",
        "Aggregated tax events, INR amounts, and estimated tax grouped by FY, source, and status.",
        SqlDatasource.DUCKDB,
        (
            'SELECT "FY", "Source_Type", "Income_Head", "Tax_Sub_Head", "Tax_Status",\n'
            '       COUNT(*) AS events, ROUND(SUM("Amount_INR"), 2) AS total_inr,\n'
            '       ROUND(SUM("Estimated_Tax"), 2) AS est_tax\n'
            'FROM "silver"."fact_tax_events"\n'
            "GROUP BY 1, 2, 3, 4, 5\n"
            "ORDER BY total_inr DESC"
        ),
    ),
    (
        "PFETL Run & Sync Health (CP)",
        "Operations",
        "Control Plane run history with commit state, Core version, and timestamps.",
        SqlDatasource.CONTROL_PLANE,
        (
            "SELECT run_id, started_at, finished_at, status, commit_state, application_version\n"
            "FROM cp_runs\n"
            "ORDER BY started_at DESC"
        ),
    ),
)


def _decode_json_object(raw_text: str | None, field_name: str) -> JsonObject:
    """Parse and narrow a JSON object column from ``saved_views``."""
    text = str(raw_text or "{}")
    try:
        parsed: object = json.loads(text)
    except json.JSONDecodeError as exc:
        raise MalformedPersistedPayloadError(
            f"Malformed JSON in saved_views.{field_name}: {exc}"
        ) from exc
    try:
        return narrow_json_object(parsed)
    except TypeError as exc:
        raise MalformedPersistedPayloadError(
            f"Expected JSON object in saved_views.{field_name}: {exc}"
        ) from exc


def _extract_optional_json_object(
    parent: JsonObject,
    key: str,
) -> JsonObject | None:
    """Extract an optional nested ``JsonObject`` field from ``context_json``."""
    val = parent.get(key)
    if val is None:
        return None
    if isinstance(val, dict):
        return narrow_json_object(val)
    raise MalformedPersistedPayloadError(
        f"Expected JSON object for context_json.{key}, got {type(val).__name__}."
    )


class SavedViewsRepository:
    """Typed CRUD repository for Guided and SQL saved views."""

    def __init__(
        self,
        db: StudioDatabase,
        preferences: PreferencesRepository | None = None,
    ) -> None:
        """Bind repository to ``StudioDatabase`` and optional ``PreferencesRepository``."""
        self._db = db
        self._preferences = preferences or PreferencesRepository(db)

    @staticmethod
    def _row_to_saved_view(row: sqlite3.Row) -> SavedViewDefinition:
        """Convert a ``saved_views`` row into a validated ``SavedViewDefinition``."""
        ctx_raw = _decode_json_object(str(row["context_json"] or "{}"), "context_json")
        spec_raw = _decode_json_object(str(row["spec_json"] or "{}"), "spec_json")
        return SavedViewDefinition(
            view_id=str(row["view_id"]),
            profile_id=str(row["profile_id"]),
            name=str(row["name"]),
            description=str(row["description"] or ""),
            kind=SavedViewKind(str(row["kind"])),
            datasource=SqlDatasource(str(row["datasource"] or SqlDatasource.DUCKDB.value)),
            page=str(row["page"] or "explorer"),
            query_spec=spec_raw if spec_raw else None,
            sql_text=str(row["sql_text"] or ""),
            period_override=_extract_optional_json_object(ctx_raw, "period_override"),
            filter_override=_extract_optional_json_object(ctx_raw, "filter_override"),
            is_starter=bool(row["is_starter"]) if "is_starter" in row.keys() else False,
            category=str(row["category"] or "Custom") if "category" in row.keys() else "Custom",
            created_at=datetime.fromisoformat(str(row["created_at"])),
            updated_at=datetime.fromisoformat(str(row["updated_at"])),
        )

    def create_saved_view(
        self,
        profile_id: str,
        name: str,
        kind: SavedViewKind,
        *,
        description: str = "",
        datasource: SqlDatasource = SqlDatasource.DUCKDB,
        page: str = "explorer",
        query_spec: JsonObject | None = None,
        sql_text: str = "",
        period_override: JsonObject | None = None,
        filter_override: JsonObject | None = None,
        is_starter: bool = False,
        category: str = "Custom",
    ) -> SavedViewDefinition:
        """Persist a new ``SavedViewDefinition``, rejecting duplicate names per profile."""
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Saved view name cannot be empty.")
        if kind == SavedViewKind.GUIDED and not query_spec:
            raise ValueError("Guided saved view requires a non-empty query_spec.")
        if kind == SavedViewKind.SQL and not sql_text.strip():
            raise ValueError("SQL saved view requires non-empty sql_text.")

        now = datetime.now(UTC).isoformat()
        view_id = f"view-{uuid.uuid4().hex[:12]}"
        ctx_json = json.dumps(
            {"period_override": period_override, "filter_override": filter_override},
            sort_keys=True,
            default=str,
        )
        spec_json = json.dumps(query_spec or {}, sort_keys=True, default=str)

        try:
            with self._db.transaction() as cursor:
                cursor.execute(
                    """
                    INSERT INTO saved_views (
                        view_id, profile_id, name, description, kind, datasource, page,
                        context_json, spec_json, sql_text, is_starter, category,
                        created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        view_id,
                        profile_id,
                        clean_name,
                        description.strip(),
                        kind.value,
                        datasource.value,
                        page,
                        ctx_json,
                        spec_json,
                        sql_text,
                        1 if is_starter else 0,
                        category.strip() or "Custom",
                        now,
                        now,
                    ),
                )
        except PersistenceIntegrityError as exc:
            raise ValueError(
                f"A saved view named '{clean_name}' already exists for this profile."
            ) from exc

        created = self.get_saved_view(view_id)
        assert created is not None
        return created

    def get_saved_view(self, view_id: str) -> SavedViewDefinition | None:
        """Fetch a saved view by ``view_id``, or ``None`` if missing."""
        row = self._db.fetch_one("SELECT * FROM saved_views WHERE view_id = ?;", (view_id,))
        return self._row_to_saved_view(row) if row is not None else None

    def list_saved_views(
        self,
        profile_id: str,
        *,
        kind: SavedViewKind | None = None,
    ) -> list[SavedViewDefinition]:
        """List saved views for ``profile_id``, optionally filtered by ``kind``."""
        if kind is not None:
            rows = self._db.fetch_all(
                """
                SELECT * FROM saved_views
                WHERE profile_id = ? AND kind = ?
                ORDER BY updated_at DESC, name ASC;
                """,
                (profile_id, kind.value),
            )
        else:
            rows = self._db.fetch_all(
                """
                SELECT * FROM saved_views
                WHERE profile_id = ?
                ORDER BY updated_at DESC, name ASC;
                """,
                (profile_id,),
            )
        return [self._row_to_saved_view(r) for r in rows]

    def update_saved_view(
        self,
        view_id: str,
        *,
        name: str | None = None,
        description: str | None = None,
        datasource: SqlDatasource | None = None,
        category: str | None = None,
        query_spec: JsonObject | None = None,
        sql_text: str | None = None,
        period_override: JsonObject | None = None,
        filter_override: JsonObject | None = None,
    ) -> SavedViewDefinition:
        """Update mutable fields of an existing saved view and refresh ``updated_at``."""
        existing = self.get_saved_view(view_id)
        if existing is None:
            raise KeyError(f"Saved view '{view_id}' not found.")

        new_name = name.strip() if name is not None else existing.name
        if not new_name:
            raise ValueError("Saved view name cannot be empty.")
        new_desc = description.strip() if description is not None else existing.description
        new_ds = datasource if datasource is not None else existing.datasource
        new_cat = (category.strip() or "Custom") if category is not None else existing.category
        new_spec = query_spec if query_spec is not None else (existing.query_spec or {})
        new_sql = sql_text if sql_text is not None else existing.sql_text
        new_period = period_override if period_override is not None else existing.period_override
        new_filter = filter_override if filter_override is not None else existing.filter_override
        now = datetime.now(UTC).isoformat()

        try:
            with self._db.transaction() as cursor:
                cursor.execute(
                    """
                    UPDATE saved_views
                    SET name = ?, description = ?, datasource = ?, category = ?,
                        context_json = ?, spec_json = ?, sql_text = ?, updated_at = ?
                    WHERE view_id = ?;
                    """,
                    (
                        new_name,
                        new_desc,
                        new_ds.value,
                        new_cat,
                        json.dumps(
                            {"period_override": new_period, "filter_override": new_filter},
                            sort_keys=True,
                            default=str,
                        ),
                        json.dumps(new_spec, sort_keys=True, default=str),
                        new_sql,
                        now,
                        view_id,
                    ),
                )
        except PersistenceIntegrityError as exc:
            raise ValueError(
                f"A saved view named '{new_name}' already exists for this profile."
            ) from exc

        updated = self.get_saved_view(view_id)
        assert updated is not None
        return updated

    def delete_saved_view(self, view_id: str) -> None:
        """Delete a saved view by ``view_id``."""
        with self._db.transaction() as cursor:
            cursor.execute("DELETE FROM saved_views WHERE view_id = ?;", (view_id,))

    def seed_default_sql_starters(
        self,
        profile_id: str,
        *,
        force_restore: bool = False,
    ) -> int:
        """Seed default SQL starter packs into ``saved_views`` in ``studio.sqlite``."""
        pref_key = f"sql_starters_seeded:{profile_id}"
        if not force_restore and self._preferences.get_preference(pref_key) == "1":
            return 0

        existing_names = {v.name for v in self.list_saved_views(profile_id)}
        inserted = 0
        for name, category, desc, ds, sql in _DEFAULT_SQL_STARTERS:
            if name in existing_names:
                continue
            self.create_saved_view(
                profile_id,
                name,
                SavedViewKind.SQL,
                description=desc,
                datasource=ds,
                sql_text=sql,
                is_starter=True,
                category=category,
            )
            inserted += 1
        self._preferences.set_preference(pref_key, "1")
        return inserted


__all__ = ["SavedViewsRepository"]
