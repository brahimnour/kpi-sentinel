"""
KPI Sentinel — Extract module
Reads the raw sales CSV file.
"""
import pandas as pd
import logging

logger = logging.getLogger(__name__)


def extract(csv_path: str) -> pd.DataFrame:
    """Load the raw sales CSV into a DataFrame."""
    logger.info(f"Extracting data from {csv_path}")
    df = pd.read_csv(csv_path)
    logger.info(f"Extracted {len(df)} rows")
    return df
