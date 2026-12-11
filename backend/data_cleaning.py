"""Reusable cleaning and validation functions for e-commerce order data."""

from typing import Dict, Iterable, Tuple

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = [
    "order_id",
    "order_date",
    "customer_id",
    "product_category",
    "region",
    "quantity",
    "unit_price",
    "discount",
    "payment_method",
    "delivery_days",
    "revenue",
]
TEXT_COLUMNS = ["order_date", "product_category", "region", "payment_method"]
NUMERIC_COLUMNS = [
    "order_id",
    "customer_id",
    "quantity",
    "unit_price",
    "discount",
    "delivery_days",
    "customer_rating",
    "revenue",
]
INTEGER_COLUMNS = ["order_id", "customer_id", "quantity", "delivery_days"]
OUTLIER_COLUMNS = [
    "quantity",
    "unit_price",
    "discount",
    "delivery_days",
    "customer_rating",
    "revenue",
]


def _require_columns(data: pd.DataFrame, columns: Iterable[str]) -> None:
    missing_columns = sorted(set(columns) - set(data.columns))
    if missing_columns:
        raise ValueError("Dataset is missing required columns: {}".format(missing_columns))


def normalize_text_fields(data: pd.DataFrame) -> pd.DataFrame:
    """Trim text fields and convert whitespace-only values to missing values."""
    cleaned = data.copy()
    for column in TEXT_COLUMNS:
        if column in cleaned.columns:
            values = cleaned[column].astype("string").str.strip()
            cleaned[column] = values.mask(values.eq(""), pd.NA)
    return cleaned


def remove_exact_duplicates(data: pd.DataFrame) -> Tuple[pd.DataFrame, int]:
    """Remove exact duplicate rows while preserving non-identical order records."""
    cleaned = data.drop_duplicates().copy()
    return cleaned, int(len(data) - len(cleaned))


def handle_missing_values(
    data: pd.DataFrame,
) -> Tuple[pd.DataFrame, Dict[str, int], int]:
    """Drop rows missing required order fields; retain optional missing ratings.

    Returns the cleaned frame, source missing counts by column, and number of
    rows removed. Values are not statistically imputed.
    """
    _require_columns(data, REQUIRED_COLUMNS)
    missing_counts = {
        column: int(count) for column, count in data.isna().sum().items()
    }
    rows_missing_required_fields = data[REQUIRED_COLUMNS].isna().any(axis=1)
    cleaned = data.loc[~rows_missing_required_fields].copy()
    return cleaned, missing_counts, int(rows_missing_required_fields.sum())


def convert_data_types(data: pd.DataFrame) -> pd.DataFrame:
    """Parse order dates and convert numeric fields to validated numeric dtypes."""
    _require_columns(data, REQUIRED_COLUMNS)
    converted = data.copy()
    converted["order_date"] = pd.to_datetime(
        converted["order_date"], format="%m/%d/%Y", errors="raise"
    )

    for column in NUMERIC_COLUMNS:
        if column not in converted.columns:
            continue
        converted[column] = pd.to_numeric(converted[column], errors="raise")
        non_null_values = converted[column].dropna().to_numpy(dtype=float)
        if not np.isfinite(non_null_values).all():
            raise ValueError("Column '{}' contains non-finite numeric values".format(column))
        if column in INTEGER_COLUMNS:
            if not np.equal(non_null_values, np.floor(non_null_values)).all():
                raise ValueError("Column '{}' must contain whole numbers".format(column))
            converted[column] = converted[column].astype("int64")

    return converted


def validate_data_consistency(data: pd.DataFrame) -> None:
    """Raise a clear error if core identifiers or measure values are invalid."""
    _require_columns(data, REQUIRED_COLUMNS)
    if data["order_id"].le(0).any() or data["customer_id"].le(0).any():
        raise ValueError("order_id and customer_id values must be positive")
    if data["quantity"].le(0).any():
        raise ValueError("quantity values must be greater than zero")
    if data["unit_price"].lt(0).any() or data["revenue"].lt(0).any():
        raise ValueError("unit_price and revenue values must not be negative")
    if data["delivery_days"].lt(0).any():
        raise ValueError("delivery_days values must not be negative")
    if "customer_rating" in data.columns:
        ratings = data["customer_rating"].dropna()
        if ratings.lt(1).any() or ratings.gt(5).any():
            raise ValueError("customer_rating values must be between 1 and 5")


def detect_iqr_outliers(
    data: pd.DataFrame, columns: Iterable[str] = OUTLIER_COLUMNS
) -> Dict[str, Dict[str, float]]:
    """Report 1.5-IQR outlier bounds and counts without removing any records."""
    _require_columns(data, columns)
    results = {}
    for column in columns:
        values = data[column].dropna()
        if values.empty:
            results[column] = {
                "lower_bound": float("nan"),
                "upper_bound": float("nan"),
                "outlier_count": 0,
            }
            continue
        first_quartile = float(values.quantile(0.25))
        third_quartile = float(values.quantile(0.75))
        interquartile_range = third_quartile - first_quartile
        lower_bound = first_quartile - 1.5 * interquartile_range
        upper_bound = third_quartile + 1.5 * interquartile_range
        outlier_count = int(
            ((values < lower_bound) | (values > upper_bound)).sum()
        )
        results[column] = {
            "lower_bound": lower_bound,
            "upper_bound": upper_bound,
            "outlier_count": outlier_count,
        }
    return results
