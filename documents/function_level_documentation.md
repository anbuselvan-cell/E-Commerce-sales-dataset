# Function-Level Documentation

This reference describes the Python functions implemented under `backend/`. DataFrame references below mean a Pandas `DataFrame`. Functions that validate invalid input raise an explicit `ValueError`; loading a nonexistent file raises `FileNotFoundError`.

## `data_loading.py`

| Function | Inputs | Output | Processing |
|---|---|---|---|
| `load_dataset(file_path=None)` | Optional CSV path; defaults to the supplied raw CSV. | DataFrame | Checks that the selected file exists, then reads it with Pandas. CSV parsing errors are allowed to surface. |
| `profile_dataset(data)` | Dataset DataFrame. | Dictionary with shape, columns, dtypes, missing and blank counts, duplicates, distinct counts, and descriptive statistics. | Summarizes data structure and quality without mutating the input. |

## `data_cleaning.py`

| Function | Inputs | Output | Processing |
|---|---|---|---|
| `_require_columns(data, columns)` | DataFrame; iterable of required column names. | `None` | Raises `ValueError` listing absent fields. |
| `normalize_text_fields(data)` | DataFrame. | Cleaned copy of DataFrame. | Trims supported text columns and changes whitespace-only strings to missing values. |
| `remove_exact_duplicates(data)` | DataFrame. | `(DataFrame, removed_count)` | Removes exact duplicate rows only; repeated IDs alone are not considered duplicates. |
| `handle_missing_values(data)` | DataFrame containing required order fields. | `(DataFrame, missing_counts, removed_count)` | Drops rows missing a required order field; does not impute values. Missing ratings remain because rating is optional for sales totals. |
| `convert_data_types(data)` | DataFrame with source-formatted `order_date` and numeric measures. | Typed DataFrame copy. | Parses dates as `%m/%d/%Y`, parses numeric columns, verifies finite values and whole-number integer columns. |
| `validate_data_consistency(data)` | Typed DataFrame. | `None` | Requires positive IDs and quantities, non-negative price/revenue/delivery days, and ratings in the observed 1–5 range. Discount bounds are not assumed. |
| `detect_iqr_outliers(data, columns=OUTLIER_COLUMNS)` | DataFrame; optional numeric column iterable. | Mapping of field to lower/upper IQR bounds and outlier count. | Uses the 1.5-IQR rule and reports but does not remove outliers. |

## `data_preprocessing.py`

| Function | Inputs | Output | Processing |
|---|---|---|---|
| `add_derived_features(data, as_of_date)` | Typed DataFrame; normalized Pandas timestamp cutoff. | Featured DataFrame copy. | Adds order year, month, year-month, future-date flag, and pre-discount sales (`quantity * unit_price`). |
| `preprocess_dataset(input_path=None, output_path=None, as_of_date=None)` | Optional input/output paths and date cutoff; defaults to raw and cleaned project CSVs and current date. | `(processed_dataframe, run_summary)` | Normalizes, removes exact duplicates, handles missing fields, converts types, validates, screens IQR outliers, adds features, and writes the cleaned CSV with ISO dates. Keeps source revenue and discount values unchanged. |

## `exploratory_data_analysis.py`

| Function | Inputs | Output | Processing |
|---|---|---|---|
| `load_cleaned_dataset(file_path=None)` | Optional cleaned CSV path. | DataFrame with parsed order dates. | Checks file existence and reads the processed CSV. |
| `calculate_kpis(data)` | Non-empty DataFrame. | Mapping of total revenue, orders, customers, AOV, average rating, and average delivery days. | Counts distinct IDs and computes mean order-level revenue by grouping on `order_id`. |
| `summarize_dimension(data, dimension)` | DataFrame and a column name. | Summary DataFrame. | Aggregates order count, revenue, average record revenue, rating, and delivery days by dimension. |
| `analyze_customer_purchasing(data)` | DataFrame. | Mapping with customer order counts and repeat-purchase summaries. | Counts distinct orders per customer ID and calculates frequency and repeat-customer measures. |
| `summarize_time_series(data)` | DataFrame with parsed `order_date` and future-date flag. | Mapping of yearly and monthly DataFrames. | Aggregates distinct orders, revenue, and future-dated order counts by period. |
| `summarize_discount_bands(data)` | DataFrame with recorded discount values. | Summary DataFrame. | Groups orders into raw numeric discount bands and calculates average revenue and quantity. |
| `run_exploratory_analysis(data)` | Cleaned DataFrame with required analysis fields. | Mapping of KPI, category, region, payment, customer, period, discount, and statistical results. | Runs the business-analysis functions and statistical-analysis module. |

## `statistical_analysis.py`

| Function | Inputs | Output | Processing |
|---|---|---|---|
| `calculate_descriptive_statistics(data, columns=STATISTIC_COLUMNS)` | DataFrame and optional iterable of numeric fields. | DataFrame indexed by field. | Calculates count, mean, median, all modes, sample standard deviation/variance, min/max, Q1/Q3, skewness, and excess kurtosis. |
| `calculate_correlations(data, columns=STATISTIC_COLUMNS)` | DataFrame and optional numeric fields. | Mapping containing Pearson and Spearman matrices. | Computes Spearman by correlating average ranks, so SciPy is not required. |
| `run_statistical_analysis(data)` | DataFrame containing statistical and outlier fields. | Mapping of descriptive statistics, correlation matrices, and IQR outliers. | Coordinates the individual statistical calculations. |

## `data_visualization.py`

| Function | Inputs | Output | Processing |
|---|---|---|---|
| `_require_columns(data, columns)` | DataFrame and required fields. | `None` | Raises `ValueError` for absent fields. |
| `_save_figure(figure, output_path)` | Matplotlib figure and file path. | Path | Creates output directory, saves a PNG, closes the figure, and returns its path. |
| `create_category_revenue_bar_chart(data, output_path)` | DataFrame and PNG path. | Path | Bars show total recorded revenue by category. |
| `create_payment_method_pie_chart(data, output_path)` | DataFrame and PNG path. | Path | Pie wedges show distinct order share by payment method. |
| `create_monthly_revenue_line_chart(data, output_path)` | DataFrame with dates and future-date flag; PNG path. | Path | Separates past/cutoff and future-dated monthly revenue series. |
| `create_revenue_histogram(data, output_path)` | DataFrame and PNG path. | Path | Displays the distribution of recorded revenue values. |
| `create_revenue_by_category_box_plot(data, output_path)` | DataFrame and PNG path. | Path | Compares category revenue distributions and outliers. |
| `create_delivery_rating_scatter_plot(data, output_path)` | DataFrame and PNG path. | Path | Plots delivery days against ratings by product category. |
| `create_correlation_heatmap(data, output_path)` | DataFrame and PNG path. | Path | Visualizes Pearson correlations among numeric measures. |
| `create_customer_rating_distribution_plot(data, output_path)` | DataFrame and PNG path. | Path | Plots the empirical cumulative distribution of ratings. |
| `create_all_visualizations(data, output_directory=None)` | DataFrame and optional output directory. | Mapping of chart names to PNG paths. | Generates the eight chart types in `reports/figures/`. |

## `api.py`

| Function | Inputs | Output | Processing |
|---|---|---|---|
| `load_dashboard_dataset(file_path=None)` | Optional processed CSV path. | DataFrame. | Reads parsed dates, checks required dashboard columns, and validates future-date flags. |
| `_parse_query_date(value, parameter)` | Date string and parameter name. | Normalized timestamp or `None`. | Requires ISO `YYYY-MM-DD`; raises an explanatory error for invalid values. |
| `_json_records(data)` | Summary DataFrame. | JSON-safe list of records. | Converts NumPy values to Python scalars and missing values to JSON null. |
| `_apply_filters(data, query)` | Full dataset and query mapping. | `(filtered_dataframe, applied_filters)` | Applies inclusive date bounds and validated region/category selections. |
| `_monthly_revenue(data)` | Filtered DataFrame. | List of month, observed revenue, and future revenue records. | Aggregates monthly values separately by future-date status. |
| `_customer_summary(data)` | Filtered DataFrame. | Customer summary mapping. | Calculates customer counts, repeat share, orders/customer, and frequency distribution. |
| `_build_dashboard_payload(data, query)` | Full dataset and filter query mapping. | JSON-ready dashboard payload. | Calculates filtered KPIs and all API chart aggregations. |
| `create_app(dataset_path=None)` | Optional cleaned CSV path. | Flask application. | Loads data once, then registers dashboard assets, health, and data API routes. |

### Flask routes

| Route | Output |
|---|---|
| `GET /` | Dashboard HTML. |
| `GET /style.css`, `GET /script.js` | Dashboard assets. |
| `GET /api/health` | Service status and loaded record count. |
| `GET /api/dashboard-data` | Filtered KPIs and chart-ready aggregates. Supports `start_date`, `end_date`, `region`, and `category`; invalid filters return HTTP 400 with a JSON error. |
