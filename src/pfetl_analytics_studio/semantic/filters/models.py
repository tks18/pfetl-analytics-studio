"""Whitelisted semantic filter vocabulary, normalization, and UI chip models."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

FilterScalar = str | int | float | bool | date


class FilterField(StrEnum):
    """Approved domain filter vocabulary."""

    # Household / Wealth
    ASSET_GROUP = "asset_group"
    ASSET_ID = "asset_id"
    INCOME_CATEGORY = "income_category"
    INCOME_SUBCATEGORY = "income_subcategory"
    INCOME_GROUP = "income_group"
    EXPENSE_CATEGORY = "expense_category"
    EXPENSE_SUBCATEGORY = "expense_subcategory"
    EXPENSE_GROUP = "expense_group"
    IS_CORE_EXPENSE = "is_core_expense"
    IS_CASH_POOL = "is_cash_pool"
    IS_ACTIVE_INCOME = "is_active_income"
    IS_PASSIVE_INCOME = "is_passive_income"
    CASHFLOW_ACTIVITY_TYPE = "cashflow_activity_type"
    IS_LIQUID = "is_liquid"

    # Investments
    ISIN = "isin"
    INSTRUMENT_NAME = "instrument_name"
    INSTRUMENT_CLASS = "instrument_class"
    INSTRUMENT_TYPE = "instrument_type"
    INSTRUMENT_SUBTYPE = "instrument_subtype"
    SECTOR = "sector"
    INDUSTRY = "industry"
    COUNTRY = "country"
    GEO = "geo"
    GEO_SUBTYPE = "geo_subtype"
    CURRENCY_ID = "currency_id"
    BENCHMARK_ID = "benchmark_id"
    TAX_TYPE = "tax_type"
    TAX_SUBTYPE = "tax_subtype"

    # Tax
    FY = "fy"
    INCOME_HEAD = "income_head"
    TAX_SUB_HEAD = "tax_sub_head"
    SOURCE_TYPE = "source_type"
    TAX_STATUS = "tax_status"
    LOT_ID = "lot_id"

    # Operations
    RUN_ID = "run_id"
    STATUS = "status"
    COMMIT_STATE = "commit_state"
    APPLICATION_VERSION = "application_version"
    FILE_CATEGORY = "file_category"
    SYNC_STATUS = "sync_status"
    EVENT_TYPE = "event_type"
    PROVIDER = "provider"
    REQUEST_STATUS = "request_status"
    FAILURE_DOMAIN = "failure_domain"
    STAGE = "stage"
    ERROR_TYPE = "error_type"
    SEVERITY = "severity"
    COMPONENT = "component"
    OPERATION = "operation"
    EVENT_CODE = "event_code"
    ENTITY_ID = "entity_id"
    CACHE_HIT = "cache_hit"
    WORKER_ID = "worker_id"
    BATCH_ID = "batch_id"


class FilterOperator(StrEnum):
    """Supported typed filter comparison operators."""

    EQ = "eq"
    IN = "in"
    BETWEEN = "between"
    GTE = "gte"
    LTE = "lte"
    CONTAINS = "contains"
    IS_NULL = "is_null"
    IS_NOT_NULL = "is_not_null"


@dataclass(frozen=True)
class FilterChip:
    """Presentation chip descriptor for displaying active semantic filters."""

    field: FilterField
    label: str
    value_display: str


def _scalar_sort_key(val: FilterScalar) -> tuple[str, str]:
    """Produce stable deterministic sort key across mixed scalar types."""
    return (type(val).__name__, str(val))


def _format_scalar(val: FilterScalar) -> str:
    """Format a scalar filter value cleanly for labels and cache keys."""
    if isinstance(val, date):
        return val.isoformat()
    return str(val)


class FilterSpec(BaseModel):
    """Immutable single-field predicate over a whitelisted semantic dimension."""

    model_config = ConfigDict(frozen=True)

    field: FilterField
    operator: FilterOperator = FilterOperator.EQ
    value: FilterScalar | tuple[FilterScalar, ...] | None = None
    label: str | None = None

    @model_validator(mode="after")
    def _validate_and_normalize(self) -> FilterSpec:
        """Validate value arity and normalize ``IN`` tuples deterministically."""
        if self.operator in (FilterOperator.IS_NULL, FilterOperator.IS_NOT_NULL):
            if self.value is not None:
                raise ValueError(
                    f"Operator '{self.operator.value}' does not accept a filter value."
                )
            return self

        if self.value is None:
            raise ValueError(f"Operator '{self.operator.value}' requires a non-None value.")

        if self.operator == FilterOperator.IN:
            raw_items = self.value if isinstance(self.value, tuple) else (self.value,)
            if not raw_items:
                raise ValueError("Operator 'in' requires at least one scalar value.")
            deduped = tuple(sorted(set(raw_items), key=_scalar_sort_key))
            object.__setattr__(self, "value", deduped)
            return self

        if self.operator == FilterOperator.BETWEEN:
            if not isinstance(self.value, tuple) or len(self.value) != 2:
                raise ValueError("Operator 'between' requires a 2-tuple (low, high).")
            low = self.value[0]
            high = self.value[1]
            if isinstance(low, (int, float)) and isinstance(high, (int, float)):
                if low > high:
                    raise ValueError("Numeric range lower bound cannot exceed upper bound.")
            elif type(low) is type(high) and _format_scalar(low) > _format_scalar(high):
                raise ValueError("Range lower bound cannot exceed upper bound.")
            return self

        if isinstance(self.value, tuple):
            raise ValueError(f"Operator '{self.operator.value}' expects a scalar, not a sequence.")
        return self

    def display_chip(self) -> FilterChip:
        """Build a human-friendly ``FilterChip`` for UI filter ribbons."""
        display_field = self.label or self.field.value.replace("_", " ").title()
        if self.operator == FilterOperator.IS_NULL:
            val_text = "is empty"
        elif self.operator == FilterOperator.IS_NOT_NULL:
            val_text = "is set"
        elif self.operator == FilterOperator.BETWEEN and isinstance(self.value, tuple):
            val_text = f"{_format_scalar(self.value[0])} .. {_format_scalar(self.value[1])}"
        elif isinstance(self.value, tuple):
            val_text = ", ".join(_format_scalar(item) for item in self.value)
        elif self.value is not None:
            op_prefix = {
                FilterOperator.EQ: "",
                FilterOperator.GTE: ">= ",
                FilterOperator.LTE: "<= ",
                FilterOperator.CONTAINS: "~ ",
            }.get(self.operator, "")
            val_text = f"{op_prefix}{_format_scalar(self.value)}"
        else:
            val_text = ""

        return FilterChip(field=self.field, label=display_field, value_display=val_text)

    def canonical_token(self) -> str:
        """Serialize filter predicate deterministically for cache keys."""
        if isinstance(self.value, tuple):
            v_str = "[" + ",".join(_format_scalar(item) for item in self.value) + "]"
        elif self.value is None:
            v_str = "null"
        else:
            v_str = _format_scalar(self.value)
        return f"{self.field.value}:{self.operator.value}:{v_str}"


class FilterSet(BaseModel):
    """Canonical normalized immutable collection of ``FilterSpec`` predicates."""

    model_config = ConfigDict(frozen=True)

    filters: tuple[FilterSpec, ...] = ()

    @field_validator("filters", mode="after")
    @classmethod
    def _sort_filters(cls, value: tuple[FilterSpec, ...]) -> tuple[FilterSpec, ...]:
        """Sort filters canonically so permutation never breaks cache keys."""
        return tuple(sorted(value, key=lambda f: f.canonical_token()))

    def with_filter(self, spec: FilterSpec) -> FilterSet:
        """Return a new ``FilterSet`` appending/updating a predicate."""
        return FilterSet(filters=(*self.filters, spec))

    def without_field(self, field: FilterField) -> FilterSet:
        """Return a new ``FilterSet`` excluding all predicates on ``field``."""
        remaining = tuple(f for f in self.filters if f.field != field)
        return FilterSet(filters=remaining)

    def validate_for(self, allowed_fields: Iterable[FilterField]) -> None:
        """Ensure all active filters belong to an approved dataset whitelist.

        Parameters
        ----------
        allowed_fields : Iterable[FilterField]
            Allowed ``FilterField`` set for the target query or dataset.

        Raises
        ------
        ValueError
            If any active filter targets a disallowed field.
        """
        allowed_set = set(allowed_fields)
        disallowed = [f.field.value for f in self.filters if f.field not in allowed_set]
        if disallowed:
            raise ValueError(
                f"Disallowed filter field(s) for target dataset: {', '.join(sorted(disallowed))}."
            )

    def to_chips(self) -> list[FilterChip]:
        """Convert active predicates into presentation ``FilterChip`` objects."""
        return [f.display_chip() for f in self.filters]

    def cache_key(self) -> str:
        """Return stable serialized filter fingerprint."""
        if not self.filters:
            return "filters:none"
        return ";".join(f.canonical_token() for f in self.filters)


__all__ = [
    "FilterChip",
    "FilterField",
    "FilterOperator",
    "FilterScalar",
    "FilterSet",
    "FilterSpec",
]
