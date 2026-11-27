# Sales Data Analysis - Summary Report

Period covered: **2026-01-02** to **2026-06-27**

## 1. Data Cleaning

- Raw rows: **247**; clean rows: **230** (17 removed).
- Total fixes logged: **99** (full list in `reports/cleaning_log.csv`).

| Fix | Count |
|---|---|
| recomputed as quantity x price | 24 |
| standardised spelling | 22 |
| missing region | 14 |
| normalised customer id | 8 |
| missing customer name | 5 |
| exact duplicate row | 4 |
| missing/invalid quantity | 4 |
| repeated order_id (kept first) | 3 |
| missing price | 3 |
| date in the future | 3 |
| invalid date | 3 |
| converted text to number | 2 |
| price did not match product | 2 |
| converted date format | 2 |

## 2. Key Numbers

| KPI | Value |
|---|---|
| Total revenue | ₹2,379,900 |
| Orders | 230 |
| Units sold | 494 |
| Average order value | ₹10,347 |
| Median order value | ₹3,500 |
| Largest order | ₹110,000 |
| Known customers | 40 |
| High-value orders (> ₹28,088) | 19 |

## 3. Revenue by Product

| product | revenue | orders | units | share_pct |
|---|---|---|---|---|
| Laptop Pro | ₹1,100,000 | 19 | 20 | 46.2 |
| Monitor | ₹756,000 | 40 | 63 | 31.8 |
| Headset Pro | ₹280,000 | 40 | 80 | 11.8 |
| Keyboard | ₹134,400 | 48 | 112 | 5.6 |
| Mouse | ₹109,500 | 83 | 219 | 4.6 |

## 4. Revenue by Region

| region | revenue | orders | units | share_pct |
|---|---|---|---|---|
| East | ₹761,300 | 67 | 142 | 32.0 |
| North | ₹622,200 | 51 | 104 | 26.1 |
| West | ₹458,300 | 54 | 124 | 19.3 |
| South | ₹404,300 | 44 | 96 | 17.0 |
| Unknown | ₹133,800 | 14 | 28 | 5.6 |

## 5. Monthly Trend

| month | revenue | orders | growth_pct |
|---|---|---|---|
| 2026-01 | ₹276,600 | 21 | - |
| 2026-02 | ₹216,800 | 29 | -21.6 |
| 2026-03 | ₹974,300 | 77 | 349.4 |
| 2026-04 | ₹304,500 | 36 | -68.7 |
| 2026-05 | ₹301,400 | 33 | -1.0 |
| 2026-06 | ₹306,300 | 34 | 1.6 |

## 6. Top 5 Customers

| customer_name | revenue | orders |
|---|---|---|
| Deepak Mishra | ₹203,000 | 6 |
| Lakshmi Iyer | ₹169,000 | 6 |
| Rohan Mehta | ₹166,500 | 6 |
| Shreya Ghosh | ₹124,200 | 6 |
| Kavya Menon | ₹116,500 | 7 |

## 7. Key Insights

- **Laptop Pro** brings in the most revenue (46.2% of total), while **Mouse** sells the most units. High-priced items drive revenue, cheap items drive volume.
- **East** is the strongest region with 32.0% of revenue.
- **2026-03** was the best month (₹974,300).
- **Friday** is the best day of the week for sales.
- Half of all orders are worth ₹3,500 or less, but the average is ₹10,347: a small number of large orders lift the average.

## 8. Charts

![00_dashboard](figures/00_dashboard.png)
![01_monthly_revenue_trend](figures/01_monthly_revenue_trend.png)
![02_revenue_by_product](figures/02_revenue_by_product.png)
![03_region_share](figures/03_region_share.png)
![04_units_vs_revenue](figures/04_units_vs_revenue.png)
![05_product_region_heatmap](figures/05_product_region_heatmap.png)
![06_order_value_distribution](figures/06_order_value_distribution.png)
![07_top_customers](figures/07_top_customers.png)
![08_weekday_sales](figures/08_weekday_sales.png)
