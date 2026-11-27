"""Step 3 - Business analysis with NumPy and Pandas."""

import numpy as np
import pandas as pd

from src.config import UNKNOWN


def kpis(df):
    """Headline numbers for the whole dataset."""
    amounts = df["amount"].to_numpy()
    return {
        "total_revenue": float(np.sum(amounts)),
        "total_orders": int(df["order_id"].nunique()),
        "units_sold": int(df["quantity"].sum()),
        "avg_order_value": float(np.mean(amounts)),
        "median_order_value": float(np.median(amounts)),
        "largest_order": float(np.max(amounts)),
        "known_customers": int(df.loc[df["customer_id"] != UNKNOWN, "customer_id"].nunique()),
        "first_date": df["date"].min().strftime("%Y-%m-%d"),
        "last_date": df["date"].max().strftime("%Y-%m-%d"),
    }


def revenue_by(df, column):
    """Revenue, orders, units and revenue share (%) grouped by one column."""
    table = (df.groupby(column)
               .agg(revenue=("amount", "sum"),
                    orders=("order_id", "count"),
                    units=("quantity", "sum"))
               .sort_values("revenue", ascending=False))
    table["share_pct"] = (table["revenue"] / table["revenue"].sum() * 100).round(1)
    return table


def monthly_trend(df):
    """Revenue and orders per month, with month-over-month growth (%)."""
    table = df.groupby("month").agg(revenue=("amount", "sum"), orders=("order_id", "count"))
    table["growth_pct"] = (table["revenue"].pct_change() * 100).round(1)
    return table


def product_region_matrix(df):
    """Pivot table: products as rows, regions as columns, revenue as values."""
    table = df.pivot_table(index="product", columns="region", values="amount",
                           aggfunc="sum", fill_value=0)
    known = [c for c in table.columns if c != UNKNOWN]
    return table[known + [c for c in table.columns if c == UNKNOWN]]  # "Unknown" last


def top_customers(df, n=10):
    known = df[df["customer_id"] != UNKNOWN]
    return (known.groupby("customer_name")
                 .agg(revenue=("amount", "sum"), orders=("order_id", "count"))
                 .sort_values("revenue", ascending=False)
                 .head(n))


def weekday_sales(df):
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return df.groupby("weekday")["amount"].sum().reindex(order, fill_value=0)


def order_size_stats(df):
    """NumPy statistics on order value: spread, percentiles, outliers (IQR rule)."""
    values = df["amount"].to_numpy()
    q1, q3 = np.percentile(values, [25, 75])
    iqr = q3 - q1
    upper = q3 + 1.5 * iqr
    return {
        "std": float(np.std(values)),
        "p25": float(q1),
        "p75": float(q3),
        "p90": float(np.percentile(values, 90)),
        "high_value_threshold": float(upper),
        "high_value_orders": int(np.sum(values > upper)),
    }
