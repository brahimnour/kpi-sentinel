"""
KPI Sentinel — Load module
Loads the star-schema tables into PostgreSQL.
"""
import logging
from sqlalchemy import create_engine, text

logger = logging.getLogger(__name__)


def get_engine(user: str, password: str, host: str, port: str, dbname: str):
    # Using the psycopg3 driver (postgresql+psycopg) instead of psycopg2.
    # psycopg2's C extension has a known Windows bug where it can raise
    # UnicodeDecodeError while parsing/handling the connection, even with
    # a plain-ASCII password, on non-English Windows locales. psycopg3
    # handles encoding natively in Python and does not have this issue.
    url = f"postgresql+psycopg://{user}:{password}@{host}:{port}/{dbname}"
    return create_engine(url, connect_args={"client_encoding": "utf8"})


def apply_schema(engine, schema_sql_path: str):
    """Run schema.sql to (re)create the star-schema tables."""
    with open(schema_sql_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()
    with engine.begin() as conn:
        for statement in schema_sql.split(";"):
            statement = statement.strip()
            if statement:
                conn.execute(text(statement))
    logger.info("Schema applied (tables created).")


def load_tables(engine, tables: dict):
    """
    Load the star-schema tables into PostgreSQL in the correct order
    (dimensions first, then the fact table) to respect foreign keys.
    """
    order = ["dim_product", "dim_city", "dim_date", "fact_sales"]
    for name in order:
        df = tables[name]
        df.to_sql(name, engine, if_exists="append", index=False, method="multi", chunksize=5000)
        logger.info(f"Loaded {len(df)} rows into {name}")
