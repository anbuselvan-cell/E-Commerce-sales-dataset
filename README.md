# E-Commerce Sales Analytics

An end-to-end data analytics project for the supplied e-commerce sales CSV. It contains business requirements, reusable Pandas/NumPy processing and analysis, Matplotlib/Seaborn visualizations, a local Flask API, and a responsive Chart.js dashboard.

## Project structure

```text
business/       Business requirements, problem statement, and questions
backend/        Loading, cleaning, preprocessing, EDA, statistics, charts, and API
frontend/       Responsive HTML, CSS, and JavaScript dashboard
documents/      Data understanding, preprocessing, architecture, and connectivity
reports/        Analysis, chart insights, recommendations, and generated figures
dataset/        Supplied raw CSV and generated cleaned CSV
notebooks/      Executable Jupyter analysis notebook
requirements.txt
```

## Dataset and interpretation limits

The supplied dataset has 5,000 records and 12 columns. The source does not identify a currency, revenue formula, discount definition, or confirmed region mapping. Its order dates run from 2022-01-01 through 2035-09-09; many rows are future-dated relative to the project reporting cutoff. The pipeline preserves and flags future-dated records instead of deleting them.

All monetary figures are shown as **unspecified dataset units**. Findings are descriptive, not causal. Review [the final data analysis report](reports/data_analysis_report.md), [visualization insights](reports/visualization_insights.md), and [business recommendations](reports/business_recommendations.md) for calculation details and caveats.

## Setup

From the project root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Python requirements include Pandas, NumPy, Matplotlib, Seaborn, Flask, and `ipykernel`. The frontend loads Chart.js 4 from jsDelivr, so an internet connection is needed for interactive charts unless Chart.js is configured locally.

## Run the data workflow

1. **Preprocess the raw dataset and export the cleaned CSV:**

   ```powershell
   python -m backend.data_preprocessing
   ```

   This writes `dataset/ecommerce_sales_cleaned.csv` and keeps the raw file unchanged. The default future-date cutoff uses the current system date. To reproduce the report cutoff, run:

   ```python
   from backend.data_preprocessing import preprocess_dataset

   cleaned_data, summary = preprocess_dataset(as_of_date="2026-12-10")
   ```

2. **Run exploratory and statistical analysis:**

   ```powershell
   python -m backend.exploratory_data_analysis
   ```

3. **Regenerate the eight static charts:**

   ```powershell
   python -m backend.data_visualization
   ```

4. **Open the notebook** `notebooks/ecommerce_analysis.ipynb` in VS Code with a Python/Jupyter kernel, or upload it to Google Colab. Run cells from top to bottom.

## Run the interactive dashboard

Ensure the cleaned CSV exists, then start the local Flask app:

```powershell
python -m backend.api
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Use the date, region, and product-category filters to recalculate KPI cards and charts. The dashboard fetches all sales values from `/api/dashboard-data`; it does not embed sample figures. Future-dated records remain included but are surfaced in a notice and separated in the time-series chart.

The API is configured for local development on `127.0.0.1` with debug mode disabled. It has no authentication and is not production-hardened.

## Documentation map

- [Business requirements](business/business_requirements.md)
- [Business problem statement](business/business_problems.md)
- [Business questions](business/business_questions.md)
- [Data understanding](documents/data_understanding.md)
- [Preprocessing policies](documents/data_preprocessing.md)
- [Project architecture](documents/project_overview.md)
- [Function-level reference](documents/function_level_documentation.md)
- [Data connectivity](documents/data_connectivity.md)
- [Data flow](documents/data_flow_documentation.md)
- [Final analysis report](reports/data_analysis_report.md)
- [Visualization insights](reports/visualization_insights.md)
- [Business recommendations](reports/business_recommendations.md)
# E-Commerce-sales-dataset
E-Commerce Sales Dataset for data analysis, statistical operations, and visualization.
