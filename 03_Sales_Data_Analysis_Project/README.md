# Sales Data Analysis Project

An end-to-end data analysis project on a messy electronics sales file (`sales.csv`, 247 orders, Jan–Jun 2026)
using **NumPy, Pandas and Matplotlib**: load → clean → analyse → visualise → report.

Dataset source: *Python Main Notes → datasets → sales.csv* (course Google Drive folder).

## Project Structure

```
Sales_Data_Analysis_Project/
├── main.py                  # runs the whole pipeline
├── requirements.txt
├── data/
│   ├── raw/sales.csv        # original file (never modified)
│   └── processed/sales_clean.csv   # generated
├── src/
│   ├── config.py            # paths and constants
│   ├── load_data.py         # Step 1: load + data-quality profile
│   ├── clean_data.py        # Step 2: cleaning rules (every fix is logged)
│   ├── analysis.py          # Step 3: KPIs, groupby, pivot, NumPy stats
│   ├── visualize.py         # Step 4: 9 Matplotlib charts
│   └── report.py            # Step 5: Markdown summary report
├── tests/test_clean_data.py # 12 unit tests (unittest)
└── reports/
    ├── summary_report.md    # generated
    ├── cleaning_log.csv     # generated: every change, with reason
    └── figures/*.png        # generated charts
```

## How to Run (PyCharm)

1. Open `PythonProject` in PyCharm (the project's `.venv` already has numpy, pandas and matplotlib).
2. Right-click `Sales_Data_Analysis_Project` → **Mark Directory as → Sources Root**.
3. Right-click `main.py` → **Run 'main'**.
4. Tests: right-click the `tests` folder → **Run 'Unittests in tests'**.

From a terminal:

```bash
cd Sales_Data_Analysis_Project
python main.py
python -m unittest discover tests
```

## Data Cleaning

| Problem in raw data | Example | Fix |
|---|---|---|
| Inconsistent spelling | `mouse `, `KEYBOARD`, ` north` | strip spaces + Title Case |
| Missing region / customer | blank | filled with `Unknown` |
| Messy customer IDs | `cust_7`, `C-12` | keep digits only |
| Quantity as text | `3 units`, `two` | converted to numbers |
| Missing or wrong price | blank, Laptop Pro at ₹12,000 | product's standard price |
| Bad amount | `Rs. 900`, `1,200`, `-500`, `950000` | recomputed as quantity × price |
| Mixed date formats | `15/04/2026`, `March 5, 2026` | parsed to one format |
| Impossible / future dates | `2026-02-31`, `2099-13-40`, 2027 dates | row removed |
| Duplicate orders | same `order_id` 2–3 times | first row kept |

Result: **247 → 230 rows**, with **99 fixes** recorded in `reports/cleaning_log.csv`.

## Key Results

| KPI | Value |
|---|---|
| Total revenue | ₹23,79,900 |
| Orders | 230 |
| Units sold | 494 |
| Average order value | ₹10,347 |
| Median order value | ₹3,500 |

- **Laptop Pro** earns 46% of revenue from only 20 units; **Mouse** sells the most units (219) but earns 4.6%.
- **East** is the top region (32% of revenue).
- **March 2026** was the best month (₹9.7 L, 77 orders), about 3× a normal month.
- **Friday** is the strongest sales day.

## Charts

| | |
|---|---|
| ![Dashboard](reports/figures/00_dashboard.png) | ![Heatmap](reports/figures/05_product_region_heatmap.png) |

All 9 charts: line, bar, horizontal bar, donut, twin-axis, heatmap, histogram, box plot and a 2×2 subplot dashboard.
