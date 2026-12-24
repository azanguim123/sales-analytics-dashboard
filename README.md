# 📊 Sales Analytics Dashboard

[![CI](https://github.com/azanguim123/sales-analytics-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/azanguim123/sales-analytics-dashboard/actions/workflows/ci.yml)

End-to-end sales analysis of the **Superstore** dataset (9,800 order lines, 4,922 orders, 793 customers, 2015–2018):
data cleaning in Python, SQL analysis in PostgreSQL, an interactive Streamlit dashboard and a **Power BI report** (DAX, Power Query, star schema).

---

## ⚠️ About the data: profit is simulated

This version of the Superstore dataset has **no profit column** (only sales).
To demonstrate a profitability analysis, the notebook generates a **simulated profit**: a random margin between
−20 % and +30 % of each sale, with a fixed seed (42) so results are reproducible.

Everything based on sales, orders, customers, regions, dates and shipping is **real**.
Everything based on profit is **illustrative only** and is labelled as simulated in the notebook, the SQL and the dashboard.

---

## 🔍 Key insights (real data)

| Topic | Finding |
|---|---|
| Growth | Sales grew **+30.6 % in 2017** and **+20.3 % in 2018**, after a small dip in 2016 (−4.3 %). |
| Seasonality | **September–December bring 51.8 % of yearly sales** (Nov 15.5 %, Dec 14.2 %, Sep 13.3 %); February is the weakest month (2.6 %). |
| Basket size | Average order value is **459 $** but the **median order is 152 $**: a few large orders lift the average. |
| Products | 1,849 products: the top 20 % make **76.9 % of sales** (Pareto); the best seller (a Canon copier) alone brings 61.6 k$. |
| Categories | Technology 36.6 %, Furniture 32.2 %, Office Supplies 31.2 % of sales; Phones (14.5 %) and Chairs (14.3 %) lead the sub-categories. |
| Regions | West (31.4 %) and East (29.6 %) bring 61 % of sales; **South is the smallest (17.2 %)**; Central has the lowest basket (426 $). |
| Customers | The top 20 % of customers bring 48.5 % of sales; **98.4 % of customers ordered more than once**. |
| Shipping | 4.0 days on average from order to shipping (Standard Class 5.0 days, Same Day 0 days). |

### Recommendations

1. Plan stock, staff and promotions for **September–December** (52 % of yearly sales).
2. Use the slow months (January–February) for campaigns and clearance.
3. Develop the **South and Central** regions.
4. Grow the basket size with bundles and cross-selling: customers already come back.
5. Collect real cost data: profitability cannot be assessed from this dataset.

---

## 🚀 Tools & Technologies

- **Python**: pandas, NumPy, Matplotlib (Jupyter notebook)
- **SQL**: PostgreSQL – aggregations, CTEs, window functions (`LAG`, `RANK`, `NTILE`, running totals)
- **Streamlit**: interactive dashboard
- **Power BI**: 3-page report – Power Query (M), date table, DAX measures (YoY, ranking, averages), slicers; saved as a Power BI Project (PBIP: TMDL + PBIR) so it is readable and versioned in Git
- **pytest + GitHub Actions**: KPI tests, and every SQL query is run on the real data in CI (DuckDB)

---

## 📂 Project Structure

```
sales-analytics-dashboard/
├── data/
│   ├── superstore.csv           # raw dataset
│   └── cleaned_superstore.csv   # output of the notebook (+ simulated profit)
├── notebook/
│   └── analysis.ipynb           # cleaning, feature engineering, EDA, insights
├── sql/
│   ├── create_tables.sql        # table matching cleaned_superstore.csv
│   ├── import_data.sql          # \copy of the CSV
│   └── analysis_queries.sql     # KPIs, time, products, customers, regions, window functions
├── dashboard/
│   ├── app.py                   # Streamlit app
│   └── metrics.py               # data loading and KPI calculations (tested)
├── powerbi/
│   ├── SalesDashboard.pbip      # open this file in Power BI Desktop
│   ├── SalesDashboard.SemanticModel/  # model: Power Query, relationships, DAX measures (TMDL)
│   └── SalesDashboard.Report/   # report pages and visuals (PBIR)
├── tests/                       # pytest (KPIs, data, Power BI project) + SQL check
├── assets/                      # screenshots
└── requirements.txt
```

---

## 📊 Dashboard

- KPIs: total sales, orders, average order value, customers, average days to ship
- Monthly sales trend
- Top 10 products and sales by sub-category
- Sales by region and by segment
- Profit and margin by category (**simulated**, clearly labelled)
- Filters: region, category, segment

---

## ▶️ How to Run

```bash
git clone https://github.com/azanguim123/sales-analytics-dashboard
cd sales-analytics-dashboard
pip install -r requirements.txt

streamlit run dashboard/app.py
```

To rebuild `cleaned_superstore.csv`, run `notebook/analysis.ipynb` from top to bottom.

### PostgreSQL

```bash
createdb sales_db
psql -d sales_db -f sql/create_tables.sql
psql -d sales_db -f sql/import_data.sql      # run from the project root
psql -d sales_db -f sql/analysis_queries.sql
```

### Tests

```bash
pip install pytest duckdb
pytest -q                    # KPI calculations and data file
python tests/check_sql.py    # loads the CSV and runs every SQL query
```

---

## 📈 Power BI Report

Three pages built on a small star schema (`Sales` fact table + `Date` table, related on the order date):

| Page | Content |
|---|---|
| **Overview** | KPI cards (sales, orders, customers, average order value, days to ship), monthly trend, sales by year with YoY % tooltip, category, region, seasonality |
| **Products & Regions** | Top 10 products (`RANKX` measure), sub-categories, region table, segments, shipping time by mode |
| **Profit (simulated)** | Simulated profit and margin, clearly labelled as illustrative |

Main DAX measures: `Total Sales`, `Orders` (`DISTINCTCOUNT`), `Avg Order Value` (`DIVIDE`), `Avg Days to Ship` (`AVERAGEX` + `DATEDIFF`), `Sales LY` (`SAMEPERIODLASTYEAR`), `Sales YoY %`, `Top 10 Product Sales` (`RANKX` over `ALLSELECTED`).
Region, category and segment slicers filter every page.

<p align="center">
  <img src="assets/powerbi_overview.png" width="800"/>
  <img src="assets/powerbi_products.png" width="800"/>
  <img src="assets/powerbi_profit.png" width="800"/>
</p>

### Open the report

1. Open `powerbi/SalesDashboard.pbip` in Power BI Desktop (recent version, PBIP/PBIR support).
2. **Transform data → Edit parameters**: set `DataFolder` to the absolute path of this repo's `data\` folder (with a trailing `\`).
3. Click **Refresh**. The data cache is local and not committed (`.gitignore`).

---

## 📸 Streamlit Dashboard Preview

<p align="center">
  <img src="assets/dashboard1.png" width="400"/>
  <img src="assets/dashboard2.png" width="400"/>
  <img src="assets/dashboard3.png" width="400"/>
</p>

---

## 🎯 Future Improvements

- Use a dataset with real cost/profit data (e.g. the 9,994-row Superstore version) for a true profitability analysis
- Customer segmentation (RFM) and cohort retention
- Plotly charts with drill-down
- Publish the Power BI report to the Power BI Service with scheduled refresh
- Deploy the dashboard online (Streamlit Community Cloud)

---

## 👨‍💻 Author

Larry Nelson Azanguim Ndongmo
