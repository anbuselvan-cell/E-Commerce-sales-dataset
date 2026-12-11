"""Statistical summaries and association measures for cleaned sales data."""

from typing import Dict, Iterable

import pandas as pd

from backend.data_cleaning import OUTLIER_COLUMNS, detect_iqr_outliers


STATISTIC_COLUMNS = [
    "quantity",
    "unit_price",
    "discount",
    "delivery_days",
    "customer_rating",
    "revenue",
]


def calculate_descriptive_statistics(
    data: pd.DataFrame, columns: Iterable[str] = STATISTIC_COLUMNS
) -> pd.DataFrame:
    """Calculate count, center, spread, quartiles, skew, kurtosis, and modes."""
    selected_columns = list(columns)
    missing_columns = sorted(set(selected_columns) - set(data.columns))
    if missing_columns:
        raise ValueError("Dataset is missing numeric fields: {}".format(missing_columns))

    results = {}
    for column in selected_columns:
        values = data[column].dropna()
        if values.empty:
            results[column] = {
                "count": 0,
                "mean": float("nan"),
                "median": float("nan"),
                "modes": tuple(),
                "standard_deviation": float("nan"),
                "variance": float("nan"),
                "minimum": float("nan"),
                "q1": float("nan"),
                "q3": float("nan"),
                "maximum": float("nan"),
                "skewness": float("nan"),
                "kurtosis": float("nan"),
            }
            continue
        results[column] = {
            "count": int(values.count()),
            "mean": float(values.mean()),
            "median": float(values.median()),
            "modes": tuple(values.mode().tolist()),
            "standard_deviation": float(values.std()),
            "variance": float(values.var()),
            "minimum": float(values.min()),
            "q1": float(values.quantile(0.25)),
            "q3": float(values.quantile(0.75)),
            "maximum": float(values.max()),
            "skewness": float(values.skew()),
            "kurtosis": float(values.kurt()),
        }
    return pd.DataFrame.from_dict(results, orient="index")


def calculate_correlations(
    data: pd.DataFrame, columns: Iterable[str] = STATISTIC_COLUMNS
) -> Dict[str, pd.DataFrame]:
    """Return Pearson and Spearman correlation matrices.

    Spearman correlation is calculated by correlating average ranks, avoiding
    an optional SciPy dependency.
    """
    selected_columns = list(columns)
    missing_columns = sorted(set(selected_columns) - set(data.columns))
    if missing_columns:
        raise ValueError("Dataset is missing numeric fields: {}".format(missing_columns))
    values = data[selected_columns]
    return {
        "pearson": values.corr(method="pearson"),
        "spearman": values.rank(method="average").corr(method="pearson"),
    }


def run_statistical_analysis(data: pd.DataFrame) -> Dict[str, object]:
    """Calculate the project's descriptive statistics, correlations, and outliers."""
    missing_columns = sorted(set(OUTLIER_COLUMNS) - set(data.columns))
    if missing_columns:
        raise ValueError("Dataset is missing analysis fields: {}".format(missing_columns))
    return {
        "descriptive_statistics": calculate_descriptive_statistics(data),
        "correlations": calculate_correlations(data),
        "iqr_outliers": detect_iqr_outliers(data, OUTLIER_COLUMNS),
    }
