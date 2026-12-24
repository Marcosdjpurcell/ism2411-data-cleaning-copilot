"""
data_cleaning.py

Cleans a messy sales CSV and writes a cleaned copy.
Run from the project folder:  python src/data_cleaning.py
"""

from pathlib import Path

import pandas as pd


def load_data(file_path: str) -> pd.DataFrame:
    """Read a CSV file and drop rows that are completely empty."""
    try:
        df = pd.read_csv(file_path, encoding="utf-8-sig", skipinitialspace=True)
    except UnicodeDecodeError:
        df = pd.read_csv(file_path, encoding="latin1", skipinitialspace=True)
    return df.dropna(how="all")


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Lowercase the column names and replace spaces and punctuation with underscores."""
    df = df.copy()
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"[^0-9a-z]+", "_", regex=True)
        .str.strip("_")
    )
    return df


def strip_text(df: pd.DataFrame) -> pd.DataFrame:
    """Remove extra spaces and stray quotes from text values."""
    df = df.copy()
    for col in df.columns:
        if not pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].str.strip(' "\'').replace("", pd.NA)
    return df


def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Fill missing prices with the median and missing quantities with 0."""
    df = df.copy()
    for col in df.columns:
        is_price = "price" in col
        is_quantity = "qty" in col or "quantity" in col
        if not (is_price or is_quantity):
            continue
        text = df[col].astype(str).str.replace(r"[$,\s]", "", regex=True)
        numbers = pd.to_numeric(text, errors="coerce")
        df[col] = numbers.fillna(numbers.median() if is_price else 0)
    return df


def remove_invalid_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows with a negative price or quantity."""
    for col in df.columns:
        if "price" in col or "qty" in col or "quantity" in col:
            df = df[df[col] >= 0]
    return df.reset_index(drop=True)


if __name__ == "__main__":
    raw_path = "data/raw/sales_data_raw.csv"
    cleaned_path = "data/processed/sales_data_clean.csv"

    df = load_data(raw_path)
    df = clean_column_names(df)
    df = strip_text(df)
    df = handle_missing_values(df)
    df = remove_invalid_rows(df)

    Path(cleaned_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(cleaned_path, index=False)

    print("Cleaning complete. First few rows:")
    print(df.head())
