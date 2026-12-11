# Milestone 3: Data Preprocessing

## Purpose

Prepare a validated, analysis-ready copy of the supplied dataset while preserving the original CSV. Cleaning decisions are explicit and avoid unsupported imputation or removal of unusual-but-possible values.

## Modules and execution

- `backend/data_cleaning.py` contains reusable text normalization, duplicate removal, missing-value handling, type conversion, validation, and IQR outlier reporting.
- `backend/data_preprocessing.py` orchestrates those steps, creates derived columns, and exports the cleaned dataset.
- Run from the project root:

  ```powershell
  python -m backend.data_preprocessing
  ```

- The pipeline writes `dataset/ecommerce_sales_cleaned.csv`; it does not overwrite the raw source file.
- For a reproducible future-date cutoff, call `preprocess_dataset(as_of_date="2026-12-10")`. If omitted, the current system date is used.

## Processing policies

1. **Text consistency:** Trim whitespace in date, category, region, and payment fields. Whitespace-only values are treated as missing.
2. **Duplicates:** Remove exact duplicate rows only. Do not remove records solely because an order ID repeats; row granularity has not been confirmed.
3. **Missing values:** Do not impute values. Drop a row only when one or more required order fields are missing. Keep a missing `customer_rating` because the order may still be useful for sales analysis.
4. **Type conversion:** Parse `order_date` using the source's month/day/year format. Convert numeric columns with explicit parsing; require IDs, quantities, and delivery days to be whole numbers.
5. **Consistency checks:** Require positive order/customer IDs and quantity; non-negative unit price, revenue, and delivery days; and ratings within the observed 1-to-5 scale. Discount is retained as recorded and is not rescaled or constrained because its definition is unknown.
6. **Outliers:** Report values beyond 1.5 times the IQR from the first or third quartile for quantity, unit price, discount, delivery days, rating, and revenue. Do not automatically delete or cap them.
7. **Feature engineering:** Add year, month, year-month, a future-date flag, and `gross_sales_before_discount` (`quantity * unit_price`). The supplied `revenue` is preserved; no competing net-revenue formula is asserted.
8. **Future dates:** Preserve all future-dated rows and flag them relative to the chosen as-of date, as approved. The source’s revenue formula, currency, and discount definition remain unknown.
9. **Export:** Write dates as ISO `YYYY-MM-DD` strings in the cleaned CSV.

## Functions

| Function | Purpose |
|---|---|
| `load_dataset(file_path=None)` | Read the supplied CSV or a provided CSV path. |
| `normalize_text_fields(data)` | Trim supported text fields and mark blank strings as missing. |
| `remove_exact_duplicates(data)` | Return the data without exact duplicate rows and the number removed. |
| `handle_missing_values(data)` | Drop rows missing required order fields; return per-column missing counts and removed-row count. |
| `convert_data_types(data)` | Parse the source date format and convert numeric fields. |
| `validate_data_consistency(data)` | Raise an explicit error when key numeric constraints are violated. |
| `detect_iqr_outliers(data, columns)` | Return IQR bounds and outlier counts without changing the data. |
| `add_derived_features(data, as_of_date)` | Add calendar, future-date, and pre-discount sales columns. |
| `preprocess_dataset(input_path, output_path, as_of_date)` | Run the pipeline, export the result, and return processed data plus a summary. |

## Completion verification

Run with `as_of_date="2026-12-10"`:

- Source rows: **5,000**
- Exact duplicate rows removed: **0**
- Rows missing required fields removed: **0**
- Output rows: **5,000**
- Missing values in the source: **0** in every column
- Date range: **2022-01-01** to **2035-09-09**
- Future-dated rows preserved and flagged: **3,195**
- IQR outliers: **67** in `revenue`; **0** in each of the other five checked fields
- CSV round-trip: **passed** (5,000 rows and expected date bounds reloaded)

The outlier count is a screening result, not a reason to remove records. Revenue and discount definitions remain unverified, so the cleaned file retains both original columns unchanged.
