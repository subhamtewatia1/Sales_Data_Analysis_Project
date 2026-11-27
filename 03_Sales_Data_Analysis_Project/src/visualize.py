"""Step 4 - Charts with Matplotlib.

Every chart is saved as a PNG in reports/figures/ and also shown on screen
(in PyCharm they appear in the "Plots" tool window on the right side).
"""

import matplotlib
import matplotlib.pyplot as plt
import numpy as np

from src import analysis
from src.config import FIGURES_DIR, SHOW_PLOTS

COLORS = ["#2a78b8", "#e07b39", "#3a9e6f", "#c94f6d", "#7a5cb8", "#8a8f98"]


def _rupees(x, _pos=None):
    if x >= 100000:
        return f"₹{x / 100000:.1f}L"
    if x >= 1000:
        return f"₹{x / 1000:.0f}K"
    return f"₹{x:.0f}"


def _save(fig, name):
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURES_DIR / name
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    if SHOW_PLOTS:
        plt.show()  # displays the chart (PyCharm: Plots tool window)
    plt.close(fig)
    return path


def _style(ax, title, xlabel="", ylabel=""):
    ax.set_title(title, fontsize=13, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)


def plot_monthly_trend(df):
    trend = analysis.monthly_trend(df)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(trend.index, trend["revenue"], marker="o", linewidth=2.5, color=COLORS[0])
    for x, y in zip(trend.index, trend["revenue"]):
        ax.annotate(_rupees(y), (x, y), textcoords="offset points", xytext=(0, 8), ha="center")
    ax.yaxis.set_major_formatter(_rupees)
    ax.grid(axis="y", alpha=0.3)
    _style(ax, "Monthly Revenue Trend", "Month", "Revenue")
    return _save(fig, "01_monthly_revenue_trend.png")


def plot_revenue_by_product(df):
    table = analysis.revenue_by(df, "product").sort_values("revenue")
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(table.index, table["revenue"], color=COLORS[0])
    for bar, share in zip(bars, table["share_pct"]):
        ax.text(bar.get_width(), bar.get_y() + bar.get_height() / 2,
                f"  {_rupees(bar.get_width())} ({share}%)", va="center")
    ax.xaxis.set_major_formatter(_rupees)
    ax.set_xlim(0, table["revenue"].max() * 1.3)
    _style(ax, "Revenue by Product", "Revenue")
    return _save(fig, "02_revenue_by_product.png")


def plot_region_share(df):
    table = analysis.revenue_by(df, "region")
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(table["revenue"], labels=table.index, autopct="%1.1f%%", startangle=90,
           colors=COLORS[:len(table)], wedgeprops={"edgecolor": "white", "linewidth": 2},
           pctdistance=0.8)
    ax.add_artist(plt.Circle((0, 0), 0.55, color="white"))  # donut hole
    ax.set_title("Revenue Share by Region", fontsize=13, fontweight="bold")
    return _save(fig, "03_region_share.png")


def plot_units_vs_revenue(df):
    """Twin-axis chart: units sold (bars) vs revenue (line) per product."""
    table = analysis.revenue_by(df, "product")
    fig, ax1 = plt.subplots(figsize=(9, 5))
    ax1.bar(table.index, table["units"], color=COLORS[1], alpha=0.8, label="Units sold")
    ax1.set_ylabel("Units sold")
    ax2 = ax1.twinx()
    ax2.plot(table.index, table["revenue"], color=COLORS[0], marker="o", linewidth=2.5, label="Revenue")
    ax2.yaxis.set_major_formatter(_rupees)
    ax2.set_ylabel("Revenue")
    fig.legend(loc="upper center", bbox_to_anchor=(0.5, 0.9))
    ax1.set_title("Units Sold vs Revenue by Product", fontsize=13, fontweight="bold")
    return _save(fig, "04_units_vs_revenue.png")


def plot_product_region_heatmap(df):
    matrix = analysis.product_region_matrix(df)
    fig, ax = plt.subplots(figsize=(9, 5))
    im = ax.imshow(matrix.values, cmap="Blues")
    ax.set_xticks(np.arange(len(matrix.columns)), labels=matrix.columns)
    ax.set_yticks(np.arange(len(matrix.index)), labels=matrix.index)
    threshold = matrix.values.max() / 2
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            value = matrix.values[i, j]
            ax.text(j, i, _rupees(value), ha="center", va="center",
                    color="white" if value > threshold else "black", fontsize=9)
    fig.colorbar(im, ax=ax, format=matplotlib.ticker.FuncFormatter(_rupees))
    ax.set_title("Revenue Heatmap: Product x Region", fontsize=13, fontweight="bold")
    return _save(fig, "05_product_region_heatmap.png")


def plot_order_value_distribution(df):
    values = df["amount"].to_numpy()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    ax1.hist(np.log10(values), bins=15, color=COLORS[2], edgecolor="white")
    ticks = [500, 1000, 5000, 10000, 50000, 200000]
    ax1.set_xticks(np.log10(ticks), labels=[_rupees(t) for t in ticks])
    _style(ax1, "Order Value Distribution (log scale)", "Order value", "Number of orders")

    products = analysis.revenue_by(df, "product").index
    data = [df.loc[df["product"] == p, "amount"] for p in products]
    ax2.boxplot(data, tick_labels=products, patch_artist=True,
                boxprops={"facecolor": "#cfe1f2"}, medianprops={"color": COLORS[3], "linewidth": 2})
    ax2.set_yscale("log")
    ax2.yaxis.set_major_formatter(_rupees)
    ax2.tick_params(axis="x", rotation=20)
    _style(ax2, "Order Value by Product (box plot)", "", "Order value")
    return _save(fig, "06_order_value_distribution.png")


def plot_top_customers(df):
    table = analysis.top_customers(df).sort_values("revenue")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(table.index, table["revenue"], color=COLORS[4])
    ax.xaxis.set_major_formatter(_rupees)
    _style(ax, "Top 10 Customers by Revenue", "Revenue")
    return _save(fig, "07_top_customers.png")


def plot_weekday_sales(df):
    series = analysis.weekday_sales(df)
    fig, ax = plt.subplots(figsize=(9, 5))
    colors = [COLORS[3] if v == series.max() else COLORS[0] for v in series]
    ax.bar([d[:3] for d in series.index], series.values, color=colors)
    ax.yaxis.set_major_formatter(_rupees)
    _style(ax, "Revenue by Day of Week (best day highlighted)", "Day", "Revenue")
    return _save(fig, "08_weekday_sales.png")


def plot_dashboard(df):
    """All key views on one 2x2 figure (subplots)."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Sales Dashboard", fontsize=16, fontweight="bold")

    trend = analysis.monthly_trend(df)
    axes[0, 0].plot(trend.index, trend["revenue"], marker="o", color=COLORS[0], linewidth=2)
    axes[0, 0].yaxis.set_major_formatter(_rupees)
    _style(axes[0, 0], "Monthly Revenue")

    prod = analysis.revenue_by(df, "product")
    axes[0, 1].bar(prod.index, prod["revenue"], color=COLORS[1])
    axes[0, 1].yaxis.set_major_formatter(_rupees)
    axes[0, 1].tick_params(axis="x", rotation=20)
    _style(axes[0, 1], "Revenue by Product")

    reg = analysis.revenue_by(df, "region")
    axes[1, 0].bar(reg.index, reg["orders"], color=COLORS[2])
    _style(axes[1, 0], "Orders by Region")

    wd = analysis.weekday_sales(df)
    axes[1, 1].plot([d[:3] for d in wd.index], wd.values, marker="s", color=COLORS[3], linewidth=2)
    axes[1, 1].yaxis.set_major_formatter(_rupees)
    _style(axes[1, 1], "Revenue by Weekday")

    return _save(fig, "00_dashboard.png")


def create_all_charts(df):
    plots = [plot_dashboard, plot_monthly_trend, plot_revenue_by_product, plot_region_share,
             plot_units_vs_revenue, plot_product_region_heatmap,
             plot_order_value_distribution, plot_top_customers, plot_weekday_sales]
    return [plot(df) for plot in plots]
