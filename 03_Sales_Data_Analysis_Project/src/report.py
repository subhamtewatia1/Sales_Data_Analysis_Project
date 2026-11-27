"""Step 5 - Write a Markdown summary report from the analysis results."""

from src import analysis
from src.config import SUMMARY_REPORT_PATH


def _money(x):
    return f"₹{x:,.0f}"


def _table(df, money_cols=()):
    """Render a DataFrame as a Markdown table (no extra libraries needed)."""
    df = df.reset_index()
    header = "| " + " | ".join(str(c) for c in df.columns) + " |"
    sep = "|" + "|".join("---" for _ in df.columns) + "|"
    rows = []
    for _, row in df.iterrows():
        cells = [_money(v) if c in money_cols else str(v) for c, v in row.items()]
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join([header, sep] + rows)


def build_report(raw_profile, clean_df, log_df, chart_paths):
    k = analysis.kpis(clean_df)
    stats = analysis.order_size_stats(clean_df)
    products = analysis.revenue_by(clean_df, "product")
    regions = analysis.revenue_by(clean_df, "region")
    trend = analysis.monthly_trend(clean_df)
    customers = analysis.top_customers(clean_df, 5)
    weekday = analysis.weekday_sales(clean_df)

    top_product = products.index[0]
    top_region = regions.index[0]
    best_month = trend["revenue"].idxmax()
    best_day = weekday.idxmax()
    top_units = products["units"].idxmax()
    reasons = log_df["reason"].value_counts() if len(log_df) else {}

    lines = [
        "# Sales Data Analysis - Summary Report",
        "",
        f"Period covered: **{k['first_date']}** to **{k['last_date']}**",
        "",
        "## 1. Data Cleaning",
        "",
        f"- Raw rows: **{raw_profile['rows']}**; clean rows: **{len(clean_df)}** "
        f"({raw_profile['rows'] - len(clean_df)} removed).",
        f"- Total fixes logged: **{len(log_df)}** (full list in `reports/cleaning_log.csv`).",
        "",
        "| Fix | Count |",
        "|---|---|",
    ]
    lines += [f"| {reason} | {count} |" for reason, count in reasons.items()]

    lines += [
        "",
        "## 2. Key Numbers",
        "",
        "| KPI | Value |",
        "|---|---|",
        f"| Total revenue | {_money(k['total_revenue'])} |",
        f"| Orders | {k['total_orders']} |",
        f"| Units sold | {k['units_sold']} |",
        f"| Average order value | {_money(k['avg_order_value'])} |",
        f"| Median order value | {_money(k['median_order_value'])} |",
        f"| Largest order | {_money(k['largest_order'])} |",
        f"| Known customers | {k['known_customers']} |",
        f"| High-value orders (> {_money(stats['high_value_threshold'])}) | {stats['high_value_orders']} |",
        "",
        "## 3. Revenue by Product",
        "",
        _table(products, money_cols=("revenue",)),
        "",
        "## 4. Revenue by Region",
        "",
        _table(regions, money_cols=("revenue",)),
        "",
        "## 5. Monthly Trend",
        "",
        _table(trend.fillna("-"), money_cols=("revenue",)),
        "",
        "## 6. Top 5 Customers",
        "",
        _table(customers, money_cols=("revenue",)),
        "",
        "## 7. Key Insights",
        "",
        f"- **{top_product}** brings in the most revenue ({products.loc[top_product, 'share_pct']}% of total), "
        f"while **{top_units}** sells the most units. High-priced items drive revenue, cheap items drive volume.",
        f"- **{top_region}** is the strongest region with {regions.loc[top_region, 'share_pct']}% of revenue.",
        f"- **{best_month}** was the best month ({_money(trend.loc[best_month, 'revenue'])}).",
        f"- **{best_day}** is the best day of the week for sales.",
        f"- Half of all orders are worth {_money(k['median_order_value'])} or less, but the average is "
        f"{_money(k['avg_order_value'])}: a small number of large orders lift the average.",
        "",
        "## 8. Charts",
        "",
    ]
    lines += [f"![{p.stem}](figures/{p.name})" for p in chart_paths]
    return "\n".join(lines) + "\n"


def save_report(text, path=SUMMARY_REPORT_PATH):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path
