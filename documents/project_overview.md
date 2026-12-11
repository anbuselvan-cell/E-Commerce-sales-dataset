# Project Overview and Architecture

## Project purpose

The E-Commerce Sales Analytics project analyzes the supplied e-commerce order dataset and presents data-backed business findings through an interactive local dashboard. Its intended stakeholders are sales leadership, marketing, and operations. Monetary values remain in unspecified dataset units because the source contains no currency metadata.

## Architecture

```mermaid
flowchart LR
    CSV[Raw CSV] --> LOAD[Data loader and profile]
    LOAD --> CLEAN[Cleaning and validation]
    CLEAN --> PROC[Feature engineering and preprocessing]
    PROC --> OUT[Cleaned CSV]
    OUT --> EDA[EDA and statistical analysis]
    OUT --> VIZ[Static visualizations]
    OUT --> API[Flask API]
    API --> UI[HTML, CSS, JavaScript dashboard]
    VIZ --> REPORTS[Analysis and visualization reports]
    EDA --> REPORTS
    BR[Business requirements and questions] --> EDA
    REPORTS --> INSIGHTS[Business insights]
```

### Layers

1. **Business definition (`business/`):** requirements, problem statement, and analysis questions.
2. **Data (`dataset/`):** supplied source CSV and generated cleaned CSV.
3. **Python analytics (`backend/`):** loading, profiling, cleaning, preprocessing, EDA, statistical analysis, visualization, and Flask API.
4. **Dashboard (`frontend/`):** responsive HTML/CSS/JavaScript served by Flask; Chart.js renders API-provided values.
5. **Evidence and documentation (`reports/`, `documents/`):** calculations, generated charts, interpretations, processing decisions, and architecture.

## Runtime and dependencies

- Python packages: Pandas, NumPy, Matplotlib, Seaborn, and Flask, listed in `requirements.txt`.
- Frontend: plain HTML, CSS, JavaScript, and Chart.js 4 from jsDelivr.
- The API reads the processed CSV from local disk and serves on `127.0.0.1:5000`.
- No database is required. The dashboard fetches data from the same local Flask origin; it does not send dataset rows to the Chart.js CDN.
- The dashboard is intended for local analysis and is not configured for production hosting or authentication.

## Project state at this milestone

Milestones 1–8 have been implemented. The raw dataset remains unchanged. The cleaned dataset and chart files are generated outputs. The notebook and top-level README provide reproducible analysis and project setup guidance.

## Important assumptions and constraints

- The dataset currently contains 5,000 records, distinct order IDs, 989 customer IDs, and no blank values or exact duplicates.
- `order_date` ranges through 2035-09-09. Future-dated records are preserved and flagged relative to the preprocessing cutoff.
- Revenue formula, currency, discount definition, and record granularity are unconfirmed.
- Categories and region labels are limited to the values observed in the supplied CSV.
- Analysis is descriptive; it does not establish cause and effect.
