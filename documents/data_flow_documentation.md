# Data Flow Documentation

## End-to-end flow

```mermaid
flowchart TD
    A[Raw CSV: ecommerce_sales_analytics_5000.csv] --> B[load_dataset and profile_dataset]
    B --> C[Trim text and identify blank values]
    C --> D[Remove exact duplicates]
    D --> E[Drop rows missing required fields; do not impute]
    E --> F[Parse dates and numeric fields]
    F --> G[Validate identifiers and measure constraints]
    G --> H[Screen IQR outliers without removal]
    H --> I[Add calendar, future-date, and gross-sales features]
    I --> J[Cleaned CSV: ecommerce_sales_cleaned.csv]
    J --> K[EDA and statistical analysis]
    J --> L[Matplotlib and Seaborn charts]
    J --> M[Flask dashboard API]
    K --> N[Analysis report]
    L --> O[Visualization insights report]
    M --> P[HTML/CSS/JavaScript dashboard]
    N --> Q[Validated business insights]
    O --> Q
    P --> Q
```

## Stage descriptions

1. **Raw data:** The supplied CSV is the immutable input. Initial profile: 5,000 rows, 12 columns, no blank values or exact duplicate rows.
2. **Load and profile:** Pandas loads the CSV and reports dimensions, types, missing/blank counts, distinct values, duplicates, and descriptive statistics.
3. **Clean:** Trim text fields; remove exact duplicate rows only; drop rows missing required order fields without statistical imputation. Missing customer ratings, if any, are retained.
4. **Convert and validate:** Parse source dates as month/day/year, convert numeric fields, and raise clear errors for malformed dates, non-finite numeric values, non-whole integer fields, invalid IDs, negative measures, or ratings outside 1–5.
5. **Outlier screening:** Apply the 1.5-IQR rule to the selected business measures. Record bounds and counts but do not delete or cap observations.
6. **Feature engineering and export:** Add calendar columns, a future-date flag, and `gross_sales_before_discount`. Preserve supplied revenue and discount values and export dates as ISO strings to the cleaned CSV.
7. **Analysis:** EDA and statistical modules calculate KPIs, grouped sales measures, customer order frequencies, time series, descriptive statistics, correlations, and IQR outlier counts.
8. **Visualization:** Matplotlib/Seaborn create eight static charts, with future-dated records separated in the time-series chart.
9. **Dashboard:** Flask loads the cleaned CSV, applies date/region/category filters, returns chart-ready aggregates, and serves the responsive frontend. The browser renders the API data with Chart.js.
10. **Business insights:** Reports interpret calculated results and disclose uncertainty, including unspecified currency, unverified revenue/discount definitions, generic region labels, and future-dated records.

## Row handling and reproducibility

- Exact duplicate rows are removed; duplicate IDs alone are not sufficient for removal.
- Required order data is not imputed. Rows missing required values are dropped and counted; optional missing ratings remain.
- Future-dated records are preserved, not excluded. They are marked relative to an explicit as-of date or the current system date.
- Outliers remain in the data. Their flags/counts support investigation, not automatic deletion.
- Re-run preprocessing before downstream analysis when the raw dataset or as-of date changes. Re-run the API after replacing the cleaned CSV.
