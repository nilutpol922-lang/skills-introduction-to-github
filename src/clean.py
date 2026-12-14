import logging

import pandas as pd


LOGGER = logging.getLogger(__name__)


def clean_data(data: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names and blank values, and remove duplicate rows."""
    cleaned = data.copy()
    original_names = list(cleaned.columns)
    if len(set(original_names)) != len(original_names):
        LOGGER.warning("Duplicate column names found")

    names = []
    seen = set()
    for index, original_name in enumerate(original_names):
        name = str(original_name).strip()
        if name != str(original_name):
            LOGGER.warning("Whitespace or invalid column name found: %s", original_name)
        if not name:
            LOGGER.warning("Blank column name found at position %d", index)
            name = f"unnamed_{index + 1}"
        if name in seen:
            LOGGER.warning("Duplicate column name found: %s", name)
            suffix = 2
            while f"{name}_{suffix}" in seen:
                suffix += 1
            name = f"{name}_{suffix}"
        seen.add(name)
        names.append(name)
    cleaned.columns = names

    for column in cleaned.select_dtypes(include="object").columns:
        cleaned[column] = cleaned[column].replace(r"^\s*$", pd.NA, regex=True)
        value_types = cleaned[column].dropna().map(type).nunique()
        if value_types > 1:
            LOGGER.warning("Mixed data types found in column %s", column)

    for column, dtype in cleaned.dtypes.items():
        LOGGER.info("Column %s has data type %s", column, dtype)
        missing = int(cleaned[column].isna().sum())
        if missing:
            LOGGER.warning("Column %s has %d missing values", column, missing)

    duplicate_rows = int(cleaned.duplicated().sum())
    if duplicate_rows:
        LOGGER.warning("Found %d duplicate rows; removing them", duplicate_rows)
        cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    return cleaned
