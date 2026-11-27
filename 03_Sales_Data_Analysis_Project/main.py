"""Sales Data Analysis Project - run the whole pipeline.

Run from PyCharm (right-click main.py -> Run) or from a terminal:
    python main.py
"""

from src import analysis
from src.clean_data import clean_sales_data
from src.config import CLEAN_DATA_PATH, CLEANING_LOG_PATH
from src.load_data import load_raw_data, print_profile, profile_data
from src.report import build_report, save_report
from src.visualize import create_all_charts


def main():
    # Step 1: load
    raw = load_raw_data()
    profile = profile_data(raw)
    print_profile(profile)

    # Step 2: clean
    clean, log = clean_sales_data(raw)
    CLEAN_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(CLEAN_DATA_PATH, index=False)
    CLEANING_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    log.to_csv(CLEANING_LOG_PATH, index=False)
    print(f"\nCleaned data: {len(raw)} -> {len(clean)} rows, {len(log)} fixes logged")
    print(f"Saved: {CLEAN_DATA_PATH}")

    # Step 3: analyse
    k = analysis.kpis(clean)
    print("\n" + "=" * 60 + "\nKEY NUMBERS\n" + "=" * 60)
    print(f"Total revenue      : ₹{k['total_revenue']:,.0f}")
    print(f"Orders             : {k['total_orders']}")
    print(f"Units sold         : {k['units_sold']}")
    print(f"Average order value: ₹{k['avg_order_value']:,.0f}")
    print("\nRevenue by product:\n", analysis.revenue_by(clean, "product"))
    print("\nRevenue by region:\n", analysis.revenue_by(clean, "region"))
    print("\nMonthly trend:\n", analysis.monthly_trend(clean))

    # Step 4: visualise
    charts = create_all_charts(clean)
    print(f"\nSaved {len(charts)} charts to reports/figures/")

    # Step 5: report
    path = save_report(build_report(profile, clean, log, charts))
    print(f"Saved report: {path}")


if __name__ == "__main__":
    main()
