"""Generate static business visualizations from the cleaned sales dataset."""

from pathlib import Path
from typing import Dict, Optional, Union

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure
from matplotlib.patches import Patch

from backend.data_preprocessing import PROJECT_ROOT


DEFAULT_FIGURES_DIRECTORY = PROJECT_ROOT / "reports" / "figures"
CORRELATION_COLUMNS = [
    "quantity",
    "unit_price",
    "discount",
    "delivery_days",
    "customer_rating",
    "revenue",
]

sns.set_theme(style="whitegrid")


def _require_columns(data: pd.DataFrame, columns: list) -> None:
    missing_columns = sorted(set(columns) - set(data.columns))
    if missing_columns:
        raise ValueError("Dataset is missing visualization fields: {}".format(missing_columns))


def _save_figure(figure: Figure, output_path: Union[str, Path]) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.tight_layout()
    figure.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(figure)
    return path


def create_category_revenue_bar_chart(
    data: pd.DataFrame, output_path: Union[str, Path]
) -> Path:
    """Plot total recorded revenue for each product category."""
    _require_columns(data, ["product_category", "revenue"])
    totals = data.groupby("product_category")["revenue"].sum().sort_values()
    figure, axes = plt.subplots(figsize=(8, 5))
    axes.bar(totals.index, totals.values, color=sns.color_palette("Blues", len(totals)), label="Recorded revenue")
    axes.set_title("Recorded Revenue by Product Category")
    axes.set_xlabel("Product category")
    axes.set_ylabel("Revenue (unspecified dataset units)")
    axes.legend(title="Measure")
    return _save_figure(figure, output_path)


def create_payment_method_pie_chart(
    data: pd.DataFrame, output_path: Union[str, Path]
) -> Path:
    """Plot the order-count share for each payment method."""
    _require_columns(data, ["payment_method", "order_id"])
    counts = data.groupby("payment_method")["order_id"].nunique().sort_values(ascending=False)
    figure, axes = plt.subplots(figsize=(8, 6))
    wedges, _, _ = axes.pie(
        counts.values,
        labels=counts.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=sns.color_palette("Set2", len(counts)),
        wedgeprops={"edgecolor": "white"},
    )
    axes.set_title("Order Share by Payment Method")
    axes.legend(wedges, counts.index, title="Payment method", loc="best")
    figure.supxlabel("Payment method (pie slices)")
    figure.supylabel("Share of orders")
    return _save_figure(figure, output_path)


def create_monthly_revenue_line_chart(
    data: pd.DataFrame, output_path: Union[str, Path]
) -> Path:
    """Plot monthly revenue while separating future-dated from past records."""
    _require_columns(data, ["order_date", "revenue", "is_future_dated"])
    monthly = (
        data.assign(order_month=data["order_date"].dt.to_period("M"))
        .groupby(["order_month", "is_future_dated"])["revenue"]
        .sum()
        .unstack()
        .sort_index()
    )
    month_dates = monthly.index.to_timestamp()
    figure, axes = plt.subplots(figsize=(12, 5))
    if False in monthly.columns:
        axes.plot(
            month_dates,
            monthly[False],
            color="#2A6F97",
            linewidth=1.6,
            label="Rows dated on/before cutoff",
        )
    if True in monthly.columns:
        axes.plot(
            month_dates,
            monthly[True],
            color="#D97706",
            linewidth=1.6,
            linestyle="--",
            label="Future-dated rows",
        )
    last_observed_date = data.loc[~data["is_future_dated"], "order_date"].max()
    if pd.notna(last_observed_date):
        axes.axvline(
            last_observed_date,
            color="#555555",
            linestyle=":",
            label="Last non-future order date",
        )
    axes.set_title("Monthly Recorded Revenue: Future-Dated Rows Separated")
    axes.set_xlabel("Order month")
    axes.set_ylabel("Revenue (unspecified dataset units)")
    axes.legend(title="Date classification")
    figure.autofmt_xdate()
    return _save_figure(figure, output_path)


def create_revenue_histogram(
    data: pd.DataFrame, output_path: Union[str, Path]
) -> Path:
    """Plot the distribution of recorded revenue per row/order ID."""
    _require_columns(data, ["revenue"])
    figure, axes = plt.subplots(figsize=(8, 5))
    axes.hist(
        data["revenue"].dropna(),
        bins=30,
        color="#4C78A8",
        edgecolor="white",
        label="Order records",
    )
    axes.set_title("Distribution of Recorded Revenue")
    axes.set_xlabel("Revenue (unspecified dataset units)")
    axes.set_ylabel("Number of order records")
    axes.legend(title="Observation")
    return _save_figure(figure, output_path)


def create_revenue_by_category_box_plot(
    data: pd.DataFrame, output_path: Union[str, Path]
) -> Path:
    """Compare the distribution and potential outliers of revenue by category."""
    _require_columns(data, ["product_category", "revenue"])
    category_order = (
        data.groupby("product_category")["revenue"].median().sort_values().index.tolist()
    )
    figure, axes = plt.subplots(figsize=(9, 5))
    sns.boxplot(
        data=data,
        x="product_category",
        y="revenue",
        order=category_order,
        color="#72A0C1",
        showfliers=True,
        ax=axes,
    )
    axes.set_title("Recorded Revenue Distribution by Product Category")
    axes.set_xlabel("Product category (ordered by median revenue)")
    axes.set_ylabel("Revenue (unspecified dataset units)")
    axes.legend(
        handles=[Patch(facecolor="#72A0C1", label="Order revenue distribution")],
        title="Measure",
    )
    return _save_figure(figure, output_path)


def create_delivery_rating_scatter_plot(
    data: pd.DataFrame, output_path: Union[str, Path]
) -> Path:
    """Plot delivery days versus customer rating, colored by category."""
    _require_columns(data, ["delivery_days", "customer_rating", "product_category"])
    correlation = data["delivery_days"].corr(data["customer_rating"])
    figure, axes = plt.subplots(figsize=(9, 6))
    sns.scatterplot(
        data=data,
        x="delivery_days",
        y="customer_rating",
        hue="product_category",
        alpha=0.45,
        s=24,
        ax=axes,
    )
    axes.set_title("Delivery Duration and Customer Rating")
    axes.set_xlabel("Delivery duration (days)")
    axes.set_ylabel("Customer rating (1 to 5)")
    axes.text(
        0.02,
        0.98,
        "Pearson r = {:.3f}".format(correlation),
        transform=axes.transAxes,
        verticalalignment="top",
        bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "none"},
    )
    axes.legend(title="Product category", loc="best")
    return _save_figure(figure, output_path)


def create_correlation_heatmap(
    data: pd.DataFrame, output_path: Union[str, Path]
) -> Path:
    """Plot Pearson correlations among numeric business measures."""
    _require_columns(data, CORRELATION_COLUMNS)
    correlations = data[CORRELATION_COLUMNS].corr(method="pearson")
    figure, axes = plt.subplots(figsize=(9, 7))
    sns.heatmap(
        correlations,
        annot=True,
        fmt=".2f",
        cmap="vlag",
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        cbar_kws={"label": "Pearson correlation"},
        ax=axes,
    )
    axes.set_title("Correlation Between Numeric Business Measures")
    axes.set_xlabel("Numeric measure")
    axes.set_ylabel("Numeric measure")
    return _save_figure(figure, output_path)


def create_customer_rating_distribution_plot(
    data: pd.DataFrame, output_path: Union[str, Path]
) -> Path:
    """Plot the empirical cumulative distribution of customer ratings."""
    _require_columns(data, ["customer_rating"])
    figure, axes = plt.subplots(figsize=(8, 5))
    sns.ecdfplot(
        data=data,
        x="customer_rating",
        color="#6A4C93",
        linewidth=2,
        label="Observed rating distribution",
        ax=axes,
    )
    axes.set_title("Cumulative Distribution of Customer Ratings")
    axes.set_xlabel("Customer rating (1 to 5)")
    axes.set_ylabel("Cumulative proportion of orders")
    axes.set_xlim(1, 5)
    axes.set_ylim(0, 1)
    axes.legend(title="Distribution")
    return _save_figure(figure, output_path)


def create_all_visualizations(
    data: pd.DataFrame,
    output_directory: Optional[Union[str, Path]] = None,
) -> Dict[str, Path]:
    """Generate all eight requested chart types and return their file paths."""
    directory = (
        Path(output_directory)
        if output_directory is not None
        else DEFAULT_FIGURES_DIRECTORY
    )
    chart_functions = {
        "category_revenue_bar": create_category_revenue_bar_chart,
        "payment_method_pie": create_payment_method_pie_chart,
        "monthly_revenue_line": create_monthly_revenue_line_chart,
        "revenue_histogram": create_revenue_histogram,
        "revenue_by_category_box_plot": create_revenue_by_category_box_plot,
        "delivery_rating_scatter": create_delivery_rating_scatter_plot,
        "correlation_heatmap": create_correlation_heatmap,
        "customer_rating_distribution": create_customer_rating_distribution_plot,
    }
    return {
        chart_name: chart_function(data, directory / "{}.png".format(chart_name))
        for chart_name, chart_function in chart_functions.items()
    }


if __name__ == "__main__":
    from backend.exploratory_data_analysis import load_cleaned_dataset

    chart_paths = create_all_visualizations(load_cleaned_dataset())
    for chart_name, chart_path in chart_paths.items():
        print("{}: {}".format(chart_name, chart_path))
