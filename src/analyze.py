import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


LOGGER = logging.getLogger(__name__)


def _find_date_column(data: pd.DataFrame) -> tuple[str | None, pd.Series | None]:
    for column in data.columns:
        name_matches = any(part in str(column).lower() for part in ("date", "time"))
        parsed = pd.to_datetime(data[column], errors="coerce")
        if parsed.notna().any() and (
            name_matches or pd.api.types.is_datetime64_any_dtype(data[column])
        ):
            return column, parsed
    return None, None


def analyze_data(data: pd.DataFrame, output_dir: str | Path) -> dict:
    """Calculate summary statistics and save analysis charts."""
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    numeric = data.select_dtypes(include=np.number)
    statistics = {}
    outliers = {}
    for column in numeric.columns:
        values = numeric[column].dropna()
        statistics[column] = {
            "mean": values.mean(),
            "median": values.median(),
            "min": values.min(),
            "max": values.max(),
            "std": values.std(),
        }
        if not values.empty:
            lower_quartile, upper_quartile = values.quantile([0.25, 0.75])
            spread = upper_quartile - lower_quartile
            count = int(
                ((values < lower_quartile - 1.5 * spread)
                 | (values > upper_quartile + 1.5 * spread)).sum()
            )
            outliers[column] = count
            if count:
                LOGGER.warning("Column %s has %d IQR outliers", column, count)
        else:
            outliers[column] = 0

    # TODO: Add domain-specific analysis logic here.
    # TODO: Add any additional metrics or visualizations needed for your project.

    charts = []
    if not numeric.empty:
        chart_path = destination / "numeric_distributions.png"
        numeric.plot(kind="box", figsize=(8, 5), rot=30)
        plt.tight_layout()
        plt.savefig(chart_path)
        plt.close()
        charts.append(chart_path.name)

    date_column, dates = _find_date_column(data)
    if date_column is not None:
        chart_path = destination / "trend.png"
        trend_values = numeric.drop(columns=[date_column], errors="ignore")
        if trend_values.empty:
            trend = dates.dropna().dt.date.value_counts().sort_index()
            plt.figure(figsize=(8, 5))
            plt.plot(trend.index.astype(str), trend.values, marker="o")
            plt.ylabel("Rows")
        else:
            trend = trend_values.assign(_date=dates).dropna(subset=["_date"])
            trend = trend.groupby(trend["_date"].dt.date)[trend_values.columns].mean()
            ax = trend.plot(figsize=(8, 5), marker="o")
            ax.set_ylabel("Mean value")
        plt.title(f"Trend over time ({date_column})")
        plt.xlabel(date_column)
        plt.xticks(rotation=30)
        plt.tight_layout()
        plt.savefig(chart_path)
        plt.close()
        charts.append(chart_path.name)

    missing = {
        column: {
            "count": int(data[column].isna().sum()),
            "percent": float(data[column].isna().mean() * 100),
        }
        for column in data.columns
    }
    return {
        "rows": len(data),
        "columns": len(data.columns),
        "statistics": statistics,
        "missing": missing,
        "outliers": outliers,
        "charts": charts,
    }
