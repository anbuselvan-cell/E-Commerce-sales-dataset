"""Business-oriented exploratory analysis for the cleaned sales dataset."""

from pathlib import Path
from typing import Dict, Optional, Union

import numpy as np
import pandas as pd

from backend.data_preprocessing import DEFAULT_CLEANED_PATH
from backend.statistical_analysis import run_statistical_analysis


def load_cleaned_dataset(
    file_path: Optional[Union[str, Path]] = None,
) -> pd.DataFrame:
    """Load the preprocessed CSV and parse its ISO-formatted order dates."""
    path = Path(file_path) if file_path is not None else DEFAULT_CLEANED_PATH
    if not path.is_file():
        raise FileNotFoundError("Cleaned dataset does not exist: {}".format(path))
    return pd.read_csv(path, parse_dates=["order_date"])


def calculate_kpis(data: pd.DataFrame) -> Dict[str, Union[int, float]]:
    """Calculate overall sales and customer measures from recorded values."""
    if data.empty:
        raise ValueError("Cannot calculate KPIs for an empty dataset")
    order_revenue = data.groupby("order_id")["revenue"].sum()
    return {
        "total_revenue": float(data["revenue"].sum()),
        "total_orders": int(data["order_id"].nunique()),
        "total_customers": int(data["customer_id"].nunique()),
        "average_order_value": float(order_revenue.mean()),
        "average_customer_rating": float(data["customer_rating"].mean()),
        "average_delivery_days": float(data["delivery_days"].mean()),
    }


def summarize_dimension(data: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """Summarize orders, revenue, ratings, and delivery by a dataset dimension."""
    if dimension not in data.columns:
        raise ValueError("Unknown grouping dimension: {}".format(dimension))
    summary = (
        data.groupby(dimension, dropna=False)
        .agg(
            orders=("order_id", "nunique"),
            revenue=("revenue", "sum"),
            average_revenue_per_record=("revenue", "mean"),
            average_customer_rating=("customer_rating", "mean"),
            average_delivery_days=("delivery_days", "mean"),
        )
        .sort_values("revenue", ascending=False)
    )
    return summary


def analyze_customer_purchasing(data: pd.DataFrame) -> Dict[str, object]:
    """Describe order frequency and repeat-customer counts."""
    orders_per_customer = data.groupby("customer_id")["order_id"].nunique()
    repeat_customers = orders_per_customer.gt(1)
    return {
        "customer_order_counts": orders_per_customer,
        "customer_count": int(orders_per_customer.size),
        "one_order_customers": int(orders_per_customer.eq(1).sum()),
        "repeat_customers": int(repeat_customers.sum()),
        "repeat_customer_share": float(repeat_customers.mean()),
        "mean_orders_per_customer": float(orders_per_customer.mean()),
        "median_orders_per_customer": float(orders_per_customer.median()),
        "minimum_orders_per_customer": int(orders_per_customer.min()),
        "maximum_orders_per_customer": int(orders_per_customer.max()),
    }


def summarize_time_series(data: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Aggregate recorded orders and revenue by month and year."""
    dated = data.assign(
        order_year=data["order_date"].dt.year,
        order_year_month=data["order_date"].dt.to_period("M"),
    )
    aggregations = {
        "orders": ("order_id", "nunique"),
        "revenue": ("revenue", "sum"),
        "future_dated_orders": ("is_future_dated", "sum"),
    }
    yearly = dated.groupby("order_year").agg(**aggregations)
    monthly = dated.groupby("order_year_month").agg(**aggregations)
    return {"yearly": yearly, "monthly": monthly}


def summarize_discount_bands(data: pd.DataFrame) -> pd.DataFrame:
    """Compare recorded outcomes across raw discount-value bands."""
    bands = pd.cut(
        data["discount"],
        bins=[-np.inf, 0.10, 0.20, 0.30, np.inf],
        labels=["<=0.10", ">0.10-0.20", ">0.20-0.30", ">0.30"],
        include_lowest=True,
    )
    return (
        data.groupby(bands, observed=True)
        .agg(
            orders=("order_id", "nunique"),
            total_revenue=("revenue", "sum"),
            average_revenue=("revenue", "mean"),
            average_quantity=("quantity", "mean"),
        )
    )


def run_exploratory_analysis(data: pd.DataFrame) -> Dict[str, object]:
    """Run the KPI, business-dimension, customer, time, and statistical analyses."""
    required_columns = [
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
    missing_columns = sorted(set(required_columns) - set(data.columns))
    if missing_columns:
        raise ValueError("Dataset is missing analysis fields: {}".format(missing_columns))

    return {
        "kpis": calculate_kpis(data),
        "by_category": summarize_dimension(data, "product_category"),
        "by_region": summarize_dimension(data, "region"),
        "by_payment_method": summarize_dimension(data, "payment_method"),
        "customer_analysis": analyze_customer_purchasing(data),
        "time_series": summarize_time_series(data),
        "discount_bands": summarize_discount_bands(data),
        "statistical_analysis": run_statistical_analysis(data),
    }


if __name__ == "__main__":
    analysis_data = load_cleaned_dataset()
    results = run_exploratory_analysis(analysis_data)
    print("KPIs:", results["kpis"])
    print("\nRevenue by category:\n", results["by_category"])
    print("\nRevenue by region:\n", results["by_region"])
    print("\nPayment method summary:\n", results["by_payment_method"])
    print("\nCustomer analysis:")
    for key, value in results["customer_analysis"].items():
        if key != "customer_order_counts":
            print("{}: {}".format(key, value))
    print("\nIQR outliers:", results["statistical_analysis"]["iqr_outliers"])
