"""Flask API and local static-file server for the e-commerce dashboard."""

from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Tuple, Union

import numpy as np
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory

from backend.data_preprocessing import DEFAULT_CLEANED_PATH, PROJECT_ROOT


FRONTEND_DIRECTORY = PROJECT_ROOT / "frontend"
REQUIRED_COLUMNS = [
    "order_id",
    "order_date",
    "customer_id",
    "product_category",
    "region",
    "quantity",
    "discount",
    "payment_method",
    "delivery_days",
    "customer_rating",
    "revenue",
    "is_future_dated",
]
DISCOUNT_BINS = [-np.inf, 0.10, 0.20, 0.30, np.inf]
DISCOUNT_LABELS = ["<=0.10", ">0.10-0.20", ">0.20-0.30", ">0.30"]


def load_dashboard_dataset(
    file_path: Optional[Union[str, Path]] = None,
) -> pd.DataFrame:
    """Load and validate the processed dataset used by API requests."""
    path = Path(file_path) if file_path is not None else DEFAULT_CLEANED_PATH
    if not path.is_file():
        raise FileNotFoundError("Cleaned dataset does not exist: {}".format(path))
    data = pd.read_csv(path, parse_dates=["order_date"])
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
    if missing_columns:
        raise ValueError("Cleaned dataset is missing columns: {}".format(missing_columns))
    if data["is_future_dated"].dtype != bool:
        values = data["is_future_dated"].astype("string").str.strip().str.lower()
        invalid_values = ~values.isin(["true", "false"])
        if invalid_values.any():
            raise ValueError("is_future_dated must contain only true or false values")
        data["is_future_dated"] = values.map({"true": True, "false": False}).astype(bool)
    return data


def _parse_query_date(value: str, parameter: str) -> Optional[pd.Timestamp]:
    if not value:
        return None
    try:
        parsed_date = datetime.strptime(value, "%Y-%m-%d")
    except ValueError as error:
        raise ValueError("{} must use YYYY-MM-DD format".format(parameter)) from error
    return pd.Timestamp(parsed_date).normalize()


def _json_records(data: pd.DataFrame) -> list:
    """Convert a DataFrame to JSON-safe records, including null numeric values."""
    records = []
    for row in data.to_dict(orient="records"):
        safe_row = {}
        for key, value in row.items():
            if pd.isna(value):
                safe_row[key] = None
            elif isinstance(value, (np.integer,)):
                safe_row[key] = int(value)
            elif isinstance(value, (np.floating,)):
                safe_row[key] = float(value)
            elif isinstance(value, (np.bool_,)):
                safe_row[key] = bool(value)
            else:
                safe_row[key] = value
        records.append(safe_row)
    return records


def _apply_filters(
    data: pd.DataFrame, query: Dict[str, str]
) -> Tuple[pd.DataFrame, Dict[str, Optional[str]]]:
    start_date = _parse_query_date(query.get("start_date", ""), "start_date")
    end_date = _parse_query_date(query.get("end_date", ""), "end_date")
    if start_date is not None and end_date is not None and start_date > end_date:
        raise ValueError("start_date must be on or before end_date")

    start_limit = start_date or data["order_date"].min().normalize()
    end_limit = end_date or data["order_date"].max().normalize()
    filtered = data.loc[
        data["order_date"].dt.normalize().between(start_limit, end_limit, inclusive="both")
    ].copy()

    region = query.get("region", "").strip()
    category = query.get("category", "").strip()
    valid_regions = set(data["region"].dropna().astype(str))
    valid_categories = set(data["product_category"].dropna().astype(str))
    if region and region not in valid_regions:
        raise ValueError("Unknown region filter: {}".format(region))
    if category and category not in valid_categories:
        raise ValueError("Unknown category filter: {}".format(category))
    if region:
        filtered = filtered.loc[filtered["region"].eq(region)]
    if category:
        filtered = filtered.loc[filtered["product_category"].eq(category)]

    return filtered, {
        "start_date": start_limit.date().isoformat(),
        "end_date": end_limit.date().isoformat(),
        "region": region or None,
        "category": category or None,
    }


def _monthly_revenue(data: pd.DataFrame) -> list:
    if data.empty:
        return []
    monthly = (
        data.assign(order_month=data["order_date"].dt.to_period("M"))
        .groupby(["order_month", "is_future_dated"])["revenue"]
        .sum()
        .unstack()
        .sort_index()
    )
    results = []
    for month, values in monthly.iterrows():
        observed = values.get(False, np.nan)
        future = values.get(True, np.nan)
        results.append(
            {
                "month": month.strftime("%Y-%m"),
                "observed_revenue": None if pd.isna(observed) else float(observed),
                "future_revenue": None if pd.isna(future) else float(future),
            }
        )
    return results


def _customer_summary(data: pd.DataFrame) -> Dict[str, object]:
    if data.empty:
        return {
            "customer_count": 0,
            "repeat_customers": 0,
            "repeat_customer_share": 0.0,
            "mean_orders_per_customer": None,
            "median_orders_per_customer": None,
            "order_frequency": [],
        }
    orders_per_customer = data.groupby("customer_id")["order_id"].nunique()
    frequency = orders_per_customer.value_counts().sort_index()
    return {
        "customer_count": int(orders_per_customer.size),
        "repeat_customers": int(orders_per_customer.gt(1).sum()),
        "repeat_customer_share": float(orders_per_customer.gt(1).mean() * 100),
        "mean_orders_per_customer": float(orders_per_customer.mean()),
        "median_orders_per_customer": float(orders_per_customer.median()),
        "order_frequency": [
            {"orders_per_customer": int(order_count), "customers": int(customer_count)}
            for order_count, customer_count in frequency.items()
        ],
    }


def _build_dashboard_payload(
    data: pd.DataFrame, query: Dict[str, str]
) -> Dict[str, object]:
    filtered, applied_filters = _apply_filters(data, query)
    order_revenue = filtered.groupby("order_id")["revenue"].sum()
    total_orders = int(filtered["order_id"].nunique())
    customer_count = int(filtered["customer_id"].nunique())

    category_summary = (
        filtered.groupby("product_category")
        .agg(
            orders=("order_id", "nunique"),
            revenue=("revenue", "sum"),
            average_rating=("customer_rating", "mean"),
        )
        .reset_index()
        .sort_values("revenue", ascending=False)
    )
    region_summary = (
        filtered.groupby("region")
        .agg(
            orders=("order_id", "nunique"),
            revenue=("revenue", "sum"),
            average_delivery_days=("delivery_days", "mean"),
            average_rating=("customer_rating", "mean"),
        )
        .reset_index()
        .sort_values("revenue", ascending=False)
    )
    payment_summary = (
        filtered.groupby("payment_method")
        .agg(orders=("order_id", "nunique"), revenue=("revenue", "sum"))
        .reset_index()
        .sort_values("orders", ascending=False)
    )

    discount_values = pd.cut(
        filtered["discount"],
        bins=DISCOUNT_BINS,
        labels=DISCOUNT_LABELS,
        include_lowest=True,
    )
    discount_summary = (
        filtered.groupby(discount_values, observed=True)
        .agg(
            orders=("order_id", "nunique"),
            average_revenue=("revenue", "mean"),
            average_discount=("discount", "mean"),
        )
        .reset_index(names="discount_band")
    )
    customer_summary = _customer_summary(filtered)

    if filtered.empty:
        average_order_value = None
        average_rating = None
        average_delivery_days = None
        delivery_rating_correlation = None
        revenue_histogram = {"labels": [], "counts": []}
    else:
        average_order_value = float(order_revenue.mean())
        average_rating = float(filtered["customer_rating"].mean())
        average_delivery_days = float(filtered["delivery_days"].mean())
        correlation = filtered["delivery_days"].corr(filtered["customer_rating"])
        delivery_rating_correlation = (
            None if pd.isna(correlation) else float(correlation)
        )
        histogram_counts, histogram_edges = np.histogram(
            filtered["revenue"].dropna(), bins=15
        )
        revenue_histogram = {
            "labels": [
                "{:,.0f}-{:,.0f}".format(start, end)
                for start, end in zip(histogram_edges[:-1], histogram_edges[1:])
            ],
            "counts": [int(count) for count in histogram_counts],
        }

    rating_scatter = []
    valid_ratings = filtered.dropna(subset=["customer_rating"])
    for category, group in valid_ratings.groupby("product_category"):
        rating_scatter.append(
            {
                "category": str(category),
                "points": [
                    {"x": int(row.delivery_days), "y": float(row.customer_rating)}
                    for row in group[["delivery_days", "customer_rating"]].itertuples(
                        index=False
                    )
                ],
            }
        )

    return {
        "filters": applied_filters,
        "options": {
            "start_date": data["order_date"].min().date().isoformat(),
            "end_date": data["order_date"].max().date().isoformat(),
            "regions": sorted(data["region"].dropna().astype(str).unique().tolist()),
            "categories": sorted(
                data["product_category"].dropna().astype(str).unique().tolist()
            ),
        },
        "kpis": {
            "total_revenue": float(filtered["revenue"].sum()),
            "total_orders": total_orders,
            "total_customers": customer_count,
            "average_order_value": average_order_value,
            "average_customer_rating": average_rating,
            "average_delivery_days": average_delivery_days,
            "future_dated_orders": int(filtered["is_future_dated"].sum()),
            "filtered_records": int(len(filtered)),
        },
        "sales_over_time": _monthly_revenue(filtered),
        "revenue_histogram": revenue_histogram,
        "by_category": _json_records(category_summary),
        "by_region": _json_records(region_summary),
        "by_payment_method": _json_records(payment_summary),
        "customer_analysis": customer_summary,
        "discount_analysis": _json_records(discount_summary),
        "delivery_analysis": {
            "average_delivery_days": average_delivery_days,
            "average_rating": average_rating,
            "delivery_rating_correlation": delivery_rating_correlation,
            "rating_scatter": rating_scatter,
        },
    }


def create_app(
    dataset_path: Optional[Union[str, Path]] = None,
) -> Flask:
    """Create the Flask app and bind its API to the cleaned dataset."""
    app = Flask(__name__)
    data = load_dashboard_dataset(dataset_path)

    @app.get("/")
    def dashboard():
        return send_from_directory(FRONTEND_DIRECTORY, "index.html")

    @app.get("/style.css")
    def dashboard_styles():
        return send_from_directory(FRONTEND_DIRECTORY, "style.css")

    @app.get("/script.js")
    def dashboard_script():
        return send_from_directory(FRONTEND_DIRECTORY, "script.js")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "records": int(len(data))})

    @app.get("/api/dashboard-data")
    def dashboard_data():
        try:
            payload = _build_dashboard_payload(data, request.args.to_dict())
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(payload)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
