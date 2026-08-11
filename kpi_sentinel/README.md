# KPI Sentinel — Automated Sales Reporting Pipeline

An ETL pipeline that loads raw sales data into a PostgreSQL data warehouse
(star schema), computes KPIs, and flags threshold-based alerts (e.g. a
city's revenue dropping more than 15% month-over-month). A Power BI
dashboard connects live to the warehouse for reporting.

## Dataset
US electronics retailer sales data (2019), 185,950 order line items,
19 products, 9 US cities. Source: [Kaggle - Sales Data](https://www.kaggle.com/datasets).

## Architecture

```
Sales Data.csv
      │
      ▼
 ┌─────────┐     ┌───────────┐     ┌──────────────────┐
 │ extract │ ──▶ │ transform │ ──▶ │  load (PostgreSQL) │
 └─────────┘     └───────────┘     └──────────────────┘
                                            │
                              ┌─────────────┴─────────────┐
                              ▼                            ▼
                    KPI & alert queries            Power BI (live connection)
                       (sql/kpi_alerts.sql)
```

## Data Model (Star Schema)
- **fact_sales** — one row per order line item (quantity, price, revenue, hour)
- **dim_product** — 19 products, mapped to 7 categories
- **dim_city** — 10 (city, state) pairs — note: "Portland" appears twice
  (OR and ME), correctly kept distinct by the (city, state) key
- **dim_date** — full calendar dimension (year, quarter, month, weekday)

## Alerts
`sql/kpi_alerts.sql` includes threshold-based checks:
- Month-over-month revenue drop > 15% by city
- Product units sold below a minimum monthly threshold

**Data quality note**: the dataset's last month (Jan 2020) is a partial
month (~1% of a normal month's volume), which triggers false "-99%"
alerts if not excluded — handled by filtering incomplete periods before
alerting in production use.

## Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure database connection
cp .env.example .env
# edit .env with your PostgreSQL credentials

# 3. Run the full pipeline
python run_pipeline.py
```

The script prints a timing breakdown (extract / transform / load) at the end.

## Performance
Full pipeline run (185,950 rows, cold start incl. schema creation):
**~32 seconds**, fully automated — versus the previous manual process
(opening 2 separate Jupyter notebooks, running cells one by one, and
manually exporting results), which took **approximately 45 minutes**.

## Tech Stack
- **ETL**: Python (pandas), SQL
- **Data Warehouse**: PostgreSQL, star-schema modeling
- **Dashboarding**: Power BI (live connection)
- **Version Control**: Git, GitHub

## Related Projects
This project supersedes and merges two earlier exploratory notebooks:
[sales-data-analysis](https://github.com/brahimnour/sales-data-analysis) and
[sales-Dashboard](https://github.com/brahimnour/sales-Dashboard).
