"""Load and profile the supplied e-commerce sales CSV."""

from pathlib import Path
from typing import Any, Dict, Optional, Union

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET_PATH = PROJECT_ROOT / "dataset" / "ecommerce_sales_analytics_5000.csv"
DatasetPath = Union[str, Path]


def load_dataset(file_path: Optional[DatasetPath] = None) -> pd.DataFrame:
    """Load a CSV dataset, using the project's supplied CSV by default.

    Args:
        file_path: Optional path to a CSV file.

    Returns:
        The CSV contents as a pandas DataFrame.

    Raises:
        FileNotFoundError: If the selected dataset path does not exist.
        pandas.errors.ParserError: If pandas cannot parse the CSV.
    """
    path = Path(file_path) if file_path is not None else DEFAULT_DATASET_PATH
    if not path.is_file():
        raise FileNotFoundError("Dataset file does not exist: {}".format(path))
    return pd.read_csv(path)


def profile_dataset(data: pd.DataFrame) -> Dict[str, Any]:
    """Return structural and descriptive information about a DataFrame.

    Args:
        data: Dataset to inspect.

    Returns:
        A dictionary containing dimensions, column types, missing and blank
        counts, duplicate-row count, distinct-value counts, and statistics.
    """
    text_columns = data.select_dtypes(include=["object", "string"]).columns
    blank_counts = {
        column: int(
            data[column]
            .map(lambda value: isinstance(value, str) and not value.strip())
            .sum()
        )
        for column in text_columns
    }

    return {
        "shape": data.shape,
        "columns": list(data.columns),
        "dtypes": {column: str(dtype) for column, dtype in data.dtypes.items()},
        "missing_values": {
            column: int(count) for column, count in data.isna().sum().items()
        },
        "blank_strings": blank_counts,
        "duplicate_rows": int(data.duplicated().sum()),
        "distinct_values": {
            column: int(count)
            for column, count in data.nunique(dropna=True).items()
        },
        "descriptive_statistics": data.describe(include="all").transpose(),
    }
