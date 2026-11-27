"""Step 2 - Clean the raw sales data.

Problems found in the raw file and how each one is fixed:

| Column        | Problem                                   | Fix                                         |
|---------------|-------------------------------------------|---------------------------------------------|
| product       | "mouse", "KEYBOARD", "laptop pro"          | strip + Title Case                          |
| region        | " north", "SOUTH", blanks                  | strip + Title Case, blank -> "Unknown"      |
| customer_id   | "cust_7", "C-12", " 15", blanks            | keep digits only, blank -> "Unknown"        |
| customer_name | blanks                                    | -> "Unknown"                                |
| quantity      | "3 units", "two", blanks                   | parse number/word; blank -> drop the row    |
| price         | blanks, wrong price for product            | use the product's standard (most common) price |
| amount        | "Rs. 900", "1,200", negatives, 950000      | recompute as quantity x price               |
| date          | "15/04/2026", "March 5, 2026", "not a date"| try several formats; invalid -> drop the row|
| date          | 2027 / 2028 dates (in the future)          | drop the row                                |
| order_id      | same order entered 2-3 times              | keep the first row of each order_id         |

Every change is written to a cleaning log so nothing is silently altered.
"""

import re
from datetime import datetime

import numpy as np
import pandas as pd

from src.config import DATE_FORMATS, NUMBER_WORDS, UNKNOWN


# ---------------------------------------------------------------- parsers
def parse_quantity(value):
    """'2' -> 2, '3 units' -> 3, 'two' -> 2, blank/garbage -> NaN."""
    if pd.isna(value):
        return np.nan
    text = str(value).strip().lower()
    match = re.search(r"\d+", text)
    if match:
        return int(match.group())
    return NUMBER_WORDS.get(text, np.nan)


def parse_amount(value):
    """'Rs. 900' -> 900.0, '1,200' -> 1200.0, 'twelve hundred' -> NaN."""
    if pd.isna(value):
        return np.nan
    text = str(value).replace(",", "").replace("Rs.", "").strip()
    try:
        return float(text)
    except ValueError:
        return np.nan


def parse_date(value):
    """Try every known format; return NaT when none of them match."""
    if pd.isna(value):
        return pd.NaT
    text = str(value).strip()
    for fmt in DATE_FORMATS:
        try:
            return pd.Timestamp(datetime.strptime(text, fmt))
        except ValueError:
            continue
    return pd.NaT


def parse_customer_id(value):
    """'cust_7' -> '7', 'C-12' -> '12', ' 15' -> '15', blank -> 'Unknown'."""
    if pd.isna(value):
        return UNKNOWN
    digits = re.sub(r"\D", "", str(value))
    return digits if digits else UNKNOWN


def clean_text(series):
    """Strip spaces and use Title Case so 'mouse' and 'MOUSE' match."""
    return series.str.strip().str.title()


# ------------------------------------------------------------- main step
def clean_sales_data(raw):
    """Return (clean_df, log_df) for a raw DataFrame read as text."""
    df = raw.copy()
    log = []

    def note(order_id, column, old, new, reason):
        log.append({"order_id": order_id, "column": column,
                    "old_value": old, "new_value": new, "reason": reason})

    # 1. Remove exact duplicate rows, then duplicate order_ids.
    exact_dups = df[df.duplicated()]
    for oid in exact_dups["order_id"]:
        note(oid, "row", "duplicate", "removed", "exact duplicate row")
    df = df.drop_duplicates()

    id_dups = df[df["order_id"].duplicated()]
    for oid in id_dups["order_id"]:
        note(oid, "row", "duplicate", "removed", "repeated order_id (kept first)")
    df = df.drop_duplicates(subset="order_id", keep="first")

    df["order_id"] = df["order_id"].astype(int)

    # 2. Text columns.
    for col in ["product", "region"]:
        before = df[col].copy()
        df[col] = clean_text(df[col])
        changed = before.notna() & (before != df[col])
        for oid, old, new in zip(df.loc[changed, "order_id"], before[changed], df.loc[changed, col]):
            note(oid, col, old, new, "standardised spelling")

    for oid in df.loc[df["region"].isna(), "order_id"]:
        note(oid, "region", None, UNKNOWN, "missing region")
    df["region"] = df["region"].fillna(UNKNOWN)

    for oid in df.loc[df["customer_name"].isna(), "order_id"]:
        note(oid, "customer_name", None, UNKNOWN, "missing customer name")
    df["customer_name"] = df["customer_name"].fillna(UNKNOWN).str.strip()

    before = df["customer_id"].copy()
    df["customer_id"] = df["customer_id"].apply(parse_customer_id)
    changed = before.fillna("") != df["customer_id"]
    for oid, old, new in zip(df.loc[changed, "order_id"], before[changed], df.loc[changed, "customer_id"]):
        note(oid, "customer_id", old, new, "normalised customer id")

    # 3. Quantity.
    before = df["quantity"].copy()
    df["quantity"] = df["quantity"].apply(parse_quantity)
    changed = before.notna() & df["quantity"].notna() & (before.str.strip() != df["quantity"].astype("Int64").astype(str))
    for oid, old, new in zip(df.loc[changed, "order_id"], before[changed], df.loc[changed, "quantity"]):
        note(oid, "quantity", old, int(new), "converted text to number")

    # 4. Price: every product has one list price -> use the most common one.
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    standard_price = df.groupby("product")["price"].agg(lambda s: s.mode().iloc[0])
    expected = df["product"].map(standard_price)
    wrong = df["price"] != expected  # also True for NaN
    for oid, old, new in zip(df.loc[wrong, "order_id"], df.loc[wrong, "price"], expected[wrong]):
        reason = "missing price" if pd.isna(old) else "price did not match product"
        note(oid, "price", old, new, reason)
    df["price"] = expected

    # 5. Date.
    before = df["date"].copy()
    df["date"] = df["date"].apply(parse_date)
    reformatted = df["date"].notna() & (before != df["date"].dt.strftime("%Y-%m-%d"))
    for oid, old, new in zip(df.loc[reformatted, "order_id"], before[reformatted], df.loc[reformatted, "date"]):
        note(oid, "date", old, new.strftime("%Y-%m-%d"), "converted date format")

    # 6. Drop rows we cannot repair: no quantity, invalid date, or a date in
    #    the future (a sale cannot happen after today -> typing error).
    today = pd.Timestamp.today().normalize()
    future = df["date"] > today
    unusable = df["quantity"].isna() | df["date"].isna() | future
    for _, row in df[unusable].iterrows():
        if pd.isna(row["quantity"]):
            reason = "missing/invalid quantity"
        elif pd.isna(row["date"]):
            reason = "invalid date"
        else:
            reason = "date in the future"
        note(row["order_id"], "row", "unusable", "removed", reason)
    df = df[~unusable].copy()
    df["quantity"] = df["quantity"].astype(int)

    # 7. Amount = quantity x price (the raw amount column is unreliable).
    raw_amount_text = df["amount"].copy()
    raw_amount = raw_amount_text.apply(parse_amount)
    df["amount"] = (df["quantity"] * df["price"]).astype(float)
    bad = raw_amount.isna() | ((raw_amount - df["amount"]).abs() > 0.01)
    for oid, old, new in zip(df.loc[bad, "order_id"], raw_amount_text[bad], df.loc[bad, "amount"]):
        note(oid, "amount", old, new, "recomputed as quantity x price")

    # 8. Helpful extra columns for analysis.
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["weekday"] = df["date"].dt.day_name()

    df = df.sort_values(["date", "order_id"]).reset_index(drop=True)
    columns = ["order_id", "date", "month", "weekday", "customer_id", "customer_name",
               "product", "region", "quantity", "price", "amount"]
    return df[columns], pd.DataFrame(log)
