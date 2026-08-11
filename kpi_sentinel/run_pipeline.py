"""
KPI Sentinel — Pipeline entry point.

Runs the full ETL pipeline: extract -> transform -> load into PostgreSQL,
and prints a timing summary (this is the number quoted on the CV/README).

Usage:
    python run_pipeline.py

Configuration is read from a .env file (see .env.example).
"""
import time
import logging
import os
from dotenv import load_dotenv

from etl.extract import extract
from etl.transform import transform
from etl.load import get_engine, apply_schema, load_tables

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

load_dotenv(encoding="utf-8")

CSV_PATH = os.getenv("CSV_PATH", "data/Sales Data.csv")
SCHEMA_SQL_PATH = os.getenv("SCHEMA_SQL_PATH", "sql/schema.sql")


def main():
    t0 = time.time()

    # 1. Extract
    t_extract_start = time.time()
    raw_df = extract(CSV_PATH)
    t_extract = time.time() - t_extract_start

    # 2. Transform
    t_transform_start = time.time()
    tables = transform(raw_df)
    t_transform = time.time() - t_transform_start

    # 3. Load
    t_load_start = time.time()
    engine = get_engine(
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "kpi_sentinel"),
    )
    apply_schema(engine, SCHEMA_SQL_PATH)
    load_tables(engine, tables)
    t_load = time.time() - t_load_start

    total = time.time() - t0

    print("\n" + "=" * 50)
    print("KPI SENTINEL — PIPELINE RUN SUMMARY")
    print("=" * 50)
    print(f"Extract : {t_extract:6.2f}s  ({len(raw_df)} raw rows)")
    print(f"Transform: {t_transform:6.2f}s  (-> {len(tables['fact_sales'])} fact rows)")
    print(f"Load    : {t_load:6.2f}s  (into PostgreSQL)")
    print("-" * 50)
    print(f"TOTAL   : {total:6.2f}s")
    print("=" * 50)
    print("\nDashboard: refresh your Power BI report to see updated KPIs.")
    print("Alerts: run sql/kpi_alerts.sql (sections 4 & 5) to check thresholds.\n")


if __name__ == "__main__":
    main()
