"""Preprocess the supplied e-commerce dataset and export an analysis-ready CSV."""

from datetime import date
from pathlib import Path
from typing import Dict, Optional, Tuple, Union

import pandas as pd

from backend.data_cleaning import (
    OUTLIER_COLUMNS,
    convert_data_types,
    detect_iqr_outliers,
    handle_missing_values,
    normalize_text_fields,
    remove_exact_duplicates,
    validate_data_consistency,
)
from backend.data_loading import DEFAULT_DATASET_PATH, PROJECT_ROOT, load_dataset


DEFAULT_CLEANED_PATH = PROJECT_ROOT / "dataset" / "ecommerce_sales_cleaned.csv"
DateValue = Union[str, date, pd.Timestamp]


def add_derived_features(
    data: pd.DataFrame, as_of_date: pd.Timestamp
) -> pd.DataFrame:
    """Add calendar, future-date, and pre-discount sales features."""
    featured = data.copy()
    featured["order_year"] = featured["order_date"].dt.year
    featured["order_month"] = featured["order_date"].dt.month
    featured["order_year_month"] = featured["order_date"].dt.strftime("%Y-%m")
    featured["is_future_dated"] = featured["order_date"].dt.normalize().gt(as_of_date)
    featured["gross_sales_before_discount"] = (
        featured["quantity"] * featured["unit_price"]
    ).round(2)
    return featured


def preprocess_dataset(
    input_path: Optional[Union[str, Path]] = None,
    output_path: Optional[Union[str, Path]] = None,
    as_of_date: Optional[DateValue] = None,
) -> Tuple[pd.DataFrame, Dict[str, object]]:
    """Clean, validate, engineer features, and export the dataset.

    Missing required order fields are not imputed: affected rows are dropped.
    Missing customer ratings are retained. The source revenue and discount
    fields are preserved because their business definitions are unconfirmed.
    Future-dated orders are kept and flagged.

    Args:
        input_path: CSV path; defaults to the supplied raw dataset.
        output_path: Destination CSV path; defaults to the cleaned dataset.
        as_of_date: Reference date for the future-date flag. Defaults to today.

    Returns:
        A tuple of the processed DataFrame and a run summary.
    """
    source_path = Path(input_path) if input_path is not None else DEFAULT_DATASET_PATH
    destination_path = (
        Path(output_path) if output_path is not None else DEFAULT_CLEANED_PATH
    )
    cutoff = (
        pd.Timestamp(as_of_date).normalize()
        if as_of_date is not None
        else pd.Timestamp.now().normalize()
    )

    source_data = load_dataset(source_path)
    normalized_data = normalize_text_fields(source_data)
    deduplicated_data, duplicate_rows_removed = remove_exact_duplicates(
        normalized_data
    )
    complete_data, missing_counts, incomplete_rows_removed = handle_missing_values(
        deduplicated_data
    )
    typed_data = convert_data_types(complete_data)
    validate_data_consistency(typed_data)
    outlier_summary = detect_iqr_outliers(typed_data, OUTLIER_COLUMNS)
    processed_data = add_derived_features(typed_data, cutoff)

    destination_path.parent.mkdir(parents=True, exist_ok=True)
    processed_data.to_csv(
        destination_path, index=False, date_format="%Y-%m-%d"
    )

    summary = {
        "source_path": str(source_path),
        "output_path": str(destination_path),
        "source_rows": int(len(source_data)),
        "exact_duplicate_rows_removed": duplicate_rows_removed,
        "rows_missing_required_fields_removed": incomplete_rows_removed,
        "missing_values_by_column_before_row_removal": missing_counts,
        "output_rows": int(len(processed_data)),
        "as_of_date": cutoff.date().isoformat(),
        "future_dated_rows_preserved_and_flagged": int(
            processed_data["is_future_dated"].sum()
        ),
        "date_range": {
            "start": processed_data["order_date"].min().date().isoformat(),
            "end": processed_data["order_date"].max().date().isoformat(),
        },
        "iqr_outliers": outlier_summary,
    }
    return processed_data, summary


if __name__ == "__main__":
    _, run_summary = preprocess_dataset()
    print("Preprocessing complete.")
    for key, value in run_summary.items():
        print("{}: {}".format(key, value))
