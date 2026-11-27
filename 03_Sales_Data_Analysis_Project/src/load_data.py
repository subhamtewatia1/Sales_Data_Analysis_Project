"""Step 1 - Load the raw CSV and print a quick data-quality profile."""

import pandas as pd

from src.config import RAW_DATA_PATH


def load_raw_data(path=RAW_DATA_PATH):
    """Read the raw sales file with every column as text.

    Reading as ``str`` keeps messy values such as "3 units" or "Rs. 900"
    intact, so the cleaning step decides how to handle them.
    """
    return pd.read_csv(path, dtype=str)


def profile_data(df):
    """Return a dict describing the main quality problems in the raw data."""
    return {
        "rows": len(df),
        "columns": list(df.columns),
        "missing_per_column": df.isna().sum().to_dict(),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "duplicate_order_ids": int(df["order_id"].duplicated().sum()),
        "distinct_products_raw": sorted(df["product"].dropna().unique().tolist()),
        "distinct_regions_raw": sorted(df["region"].dropna().unique().tolist()),
    }


def print_profile(profile):
    print("=" * 60)
    print("RAW DATA PROFILE")
    print("=" * 60)
    print(f"Rows: {profile['rows']}")
    print(f"Columns: {', '.join(profile['columns'])}")
    print("Missing values per column:")
    for col, n in profile["missing_per_column"].items():
        if n:
            print(f"  - {col}: {n}")
    print(f"Exact duplicate rows: {profile['exact_duplicate_rows']}")
    print(f"Duplicate order_ids: {profile['duplicate_order_ids']}")
    print(f"Product spellings: {profile['distinct_products_raw']}")
    print(f"Region spellings: {profile['distinct_regions_raw']}")


if __name__ == "__main__":
    print_profile(profile_data(load_raw_data()))
