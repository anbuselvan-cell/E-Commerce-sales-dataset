# Milestone 2: Data Understanding

## Purpose

Describe the supplied dataset's structure, field types, completeness, duplicates, distinct values, and basic statistics before cleaning or transforming it.

## Source and loading

- **Source file:** `dataset/ecommerce_sales_analytics_5000.csv`
- **Loader:** `backend/data_loading.py`
- **Load command from the project root:**

  ```python
  from backend.data_loading import load_dataset, profile_dataset

  data = load_dataset()
  profile = profile_dataset(data)
  print(profile["shape"])
  print(profile["descriptive_statistics"])
  ```

  `load_dataset()` uses the supplied CSV by default. Pass a path to load another CSV. A missing file raises `FileNotFoundError`; CSV parsing errors are not suppressed.

## Structure and data types

- **Rows:** 5,000
- **Columns:** 12
- **Numeric columns (8):** `order_id`, `customer_id`, `quantity`, `unit_price`, `discount`, `delivery_days`, `customer_rating`, `revenue`
- **Text columns (4):** `order_date`, `product_category`, `region`, `payment_method`
- `order_date` is currently read as text; its observed values parse as dates from **2022-01-01** through **2035-09-09**. This range extends beyond the current project date, so the future-dated records need validation before time-based interpretation.

| Column | Pandas dtype | Distinct non-null values |
|---|---:|---:|
| `order_id` | `int64` | 5,000 |
| `order_date` | `str` | 5,000 |
| `customer_id` | `int64` | 989 |
| `product_category` | `str` | 4 |
| `region` | `str` | 4 |
| `quantity` | `int64` | 7 |
| `unit_price` | `float64` | 4,788 |
| `discount` | `float64` | 36 |
| `payment_method` | `str` | 3 |
| `delivery_days` | `int64` | 11 |
| `customer_rating` | `float64` | 41 |
| `revenue` | `float64` | 4,940 |

Observed categorical values:

- `product_category`: Beauty, Clothing, Electronics, Home
- `region`: East, North, South, West
- `payment_method`: COD, Card, Wallet

## Completeness and duplicate checks

- Missing values: **0** across all 12 columns.
- Blank text values: **0**.
- Exact duplicate rows: **0**.
- Distinct order IDs: **5,000**.
- Distinct customer IDs: **989**.

These are initial checks only; they do not prove that the records are valid or that identifiers and measures have the intended business meaning.

## Descriptive statistics

The following summaries are calculated from the supplied values. Currency and field definitions have not been independently confirmed.

| Numeric field | Mean | Median | Standard deviation | Minimum | Maximum |
|---|---:|---:|---:|---:|---:|
| `quantity` | 4.0448 | 4 | 2.0204 | 1 | 7 |
| `unit_price` | 308.4188 | 309.89 | 169.2594 | 15.15 | 599.96 |
| `discount` | 0.1800 | 0.18 | 0.1014 | 0.00 | 0.35 |
| `delivery_days` | 6.1188 | 6 | 3.1533 | 1 | 11 |
| `customer_rating` | 2.9740 | 3 | 1.1577 | 1.0 | 5.0 |
| `revenue` | 1,021.9551 | 796.65 | 825.5842 | 11.21 | 4,119.33 |

Pandas `describe()` also provides counts and quartiles. `profile_dataset()` returns the full statistics table so later analysis can inspect those values without relying only on this abbreviated summary.

## Initial observations and limitations

1. `order_date` is text in the source and needs explicit date parsing in preprocessing.
2. The date range contains future dates; confirm whether these are intentional, synthetic, or erroneous before reporting trends.
3. `discount` values range from 0 to 0.35, but the business definition and whether values are fractions or another scale remain unverified.
4. `revenue` and `unit_price` have no currency metadata. The calculation of revenue is also not confirmed.
5. The dataset has no product SKU, cost, return, inventory, customer demographic, or campaign fields; analyses requiring those concepts are unsupported.
6. Although order IDs are unique in this file, row granularity should be confirmed before treating every record as exactly one complete order.

## Milestone 2 completion check

- [x] Loaded the supplied CSV with Pandas.
- [x] Recorded row/column counts, column names, and inferred data types.
- [x] Checked missing and blank values and exact duplicate rows.
- [x] Counted distinct values and recorded available category, region, and payment values.
- [x] Generated descriptive statistics for numeric fields.
- [x] Inspected the date range and recorded the future-date caveat.
