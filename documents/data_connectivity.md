# Data Connectivity

## Dataset connection

- **Raw source:** `dataset/ecommerce_sales_analytics_5000.csv`
- **Raw reader:** `backend/data_loading.py` uses `pandas.read_csv`.
- **Processed source:** `dataset/ecommerce_sales_cleaned.csv`
- **Dashboard reader:** `backend/api.py` loads the processed CSV once when `create_app()` creates the Flask app.
- The cleaned export is regenerated with `python -m backend.data_preprocessing`. To reproduce the current date flags, pass `as_of_date="2026-12-10"` to `preprocess_dataset`; otherwise the current system date is used.
- There is no database connection in this version. The CSV files are the persistent data source.

## Python processing connection

The preprocessing layer reads the raw file, applies the documented missing/duplicate/type/consistency policies, creates derived columns, and exports the processed CSV. EDA, statistical, and visualization modules read that processed output so their results use the same cleaned dataset.

Key derived fields consumed by analysis and the API:

- `order_year`, `order_month`, and `order_year_month`
- `is_future_dated`
- `gross_sales_before_discount`

The original `revenue` and `discount` columns are retained as recorded.

## API connectivity

Run the local service from the project root:

```powershell
python -m backend.api
```

The Flask server binds to `127.0.0.1:5000` with debug mode disabled.

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | Confirms API availability and loaded record count. |
| `GET /api/dashboard-data` | Returns KPIs, chart aggregates, customer analysis, and available filter options. |

Optional query parameters for `/api/dashboard-data`:

- `start_date=YYYY-MM-DD`
- `end_date=YYYY-MM-DD`
- `region=<dataset region>`
- `category=<dataset category>`

Date bounds are inclusive. Region and category selections must match values in the loaded dataset. Invalid dates, reversed date ranges, and unsupported dimension values return HTTP 400 with a JSON error message. Requests with no matching records return a valid empty result with zero counts and null averages.

## Frontend connection

The Flask service returns `frontend/index.html` at `/` and serves `/style.css` and `/script.js`. The JavaScript requests `/api/dashboard-data` from the same origin; no separate CORS configuration is needed. Filter controls are serialized into query parameters, and the API response supplies every KPI, chart series, and filter option. The frontend contains labels and formatting rules, not sample sales values.

Chart.js 4 is loaded from jsDelivr. The dashboard sends its data requests only to the local Flask service; the external script host receives no sales dataset from the application.

## Connectivity limitations

- This is a local, single-process setup intended for development and analysis, not a production deployment.
- The API has no authentication and should not be exposed to a public network without appropriate security controls.
- The charting library requires network access to its CDN unless a local Chart.js copy is configured.
- The API reads the dataset at application startup; restart the service after regenerating the cleaned CSV.
