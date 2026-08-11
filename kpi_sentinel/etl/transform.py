"""
KPI Sentinel — Transform module
Cleans the raw sales data and builds the star-schema tables
(dim_product, dim_city, dim_date, fact_sales) ready for loading.
"""
import pandas as pd
import logging

logger = logging.getLogger(__name__)

CATEGORY_MAP = {
    "Macbook Pro Laptop": "Computers", "ThinkPad Laptop": "Computers",
    "27in FHD Monitor": "Monitors", "20in Monitor": "Monitors",
    "34in Ultrawide Monitor": "Monitors", "27in 4K Gaming Monitor": "Monitors",
    "USB-C Charging Cable": "Accessories", "Lightning Charging Cable": "Accessories",
    "AA Batteries (4-pack)": "Accessories", "AAA Batteries (4-pack)": "Accessories",
    "Wired Headphones": "Audio", "Bose SoundSport Headphones": "Audio",
    "Apple Airpods Headphones": "Audio",
    "Google Phone": "Phones", "iPhone": "Phones", "Vareebadd Phone": "Phones",
    "Flatscreen TV": "TVs",
    "LG Washing Machine": "Appliances", "LG Dryer": "Appliances",
}


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Basic cleaning: drop nulls/dupes, parse dates, parse address."""
    df = df.dropna(subset=["Order ID", "Product", "Order Date", "Purchase Address"]).copy()
    df = df.drop_duplicates()

    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df = df.dropna(subset=["Order Date"])

    # Parse "136 Church St, New York City, NY 10001" -> city, state
    addr_parts = df["Purchase Address"].str.split(",", expand=True)
    df["city_clean"] = addr_parts[1].str.strip()
    df["state_clean"] = addr_parts[2].str.strip().str.split(" ").str[0]

    df["category"] = df["Product"].map(CATEGORY_MAP)
    logger.info(f"Cleaned data: {len(df)} rows remain")
    return df


def build_dim_product(df: pd.DataFrame) -> pd.DataFrame:
    products = df[["Product", "category"]].drop_duplicates().rename(
        columns={"Product": "product_name"}
    ).reset_index(drop=True)
    products.insert(0, "product_id", range(1, len(products) + 1))
    return products


def build_dim_city(df: pd.DataFrame) -> pd.DataFrame:
    cities = df[["city_clean", "state_clean"]].drop_duplicates().rename(
        columns={"city_clean": "city", "state_clean": "state"}
    ).reset_index(drop=True)
    cities.insert(0, "city_id", range(1, len(cities) + 1))
    return cities


def build_dim_date(df: pd.DataFrame) -> pd.DataFrame:
    dates = pd.DataFrame({"full_date": df["Order Date"].dt.date.unique()})
    dates["full_date"] = pd.to_datetime(dates["full_date"])
    dates["date_id"] = dates["full_date"].dt.strftime("%Y%m%d").astype(int)
    dates["year"] = dates["full_date"].dt.year
    dates["quarter"] = "Q" + dates["full_date"].dt.quarter.astype(str)
    dates["month"] = dates["full_date"].dt.month
    dates["month_name"] = dates["full_date"].dt.strftime("%B")
    dates["day"] = dates["full_date"].dt.day
    dates["weekday_name"] = dates["full_date"].dt.strftime("%A")
    dates["is_weekend"] = dates["full_date"].dt.dayofweek.isin([5, 6])
    return dates[["date_id", "full_date", "year", "quarter", "month",
                  "month_name", "day", "weekday_name", "is_weekend"]]


def build_fact_sales(df: pd.DataFrame, dim_product: pd.DataFrame,
                      dim_city: pd.DataFrame, dim_date: pd.DataFrame) -> pd.DataFrame:
    product_map = dict(zip(dim_product["product_name"], dim_product["product_id"]))
    city_map = {(r.city, r.state): r.city_id for r in dim_city.itertuples()}

    fact = df.copy()
    fact["product_id"] = fact["Product"].map(product_map)
    fact["city_id"] = list(zip(fact["city_clean"], fact["state_clean"]))
    fact["city_id"] = fact["city_id"].map(city_map)
    fact["date_id"] = fact["Order Date"].dt.strftime("%Y%m%d").astype(int)
    fact["revenue"] = fact["Quantity Ordered"] * fact["Price Each"]

    fact_out = fact[["Order ID", "product_id", "city_id", "date_id",
                      "Quantity Ordered", "Price Each", "revenue", "Hour"]].rename(
        columns={
            "Order ID": "order_id",
            "Quantity Ordered": "quantity_ordered",
            "Price Each": "price_each",
            "Hour": "order_hour",
        }
    )
    return fact_out


def transform(raw_df: pd.DataFrame) -> dict:
    """Run the full transform step, returns a dict of the 4 star-schema tables."""
    df = clean(raw_df)
    dim_product = build_dim_product(df)
    dim_city = build_dim_city(df)
    dim_date = build_dim_date(df)
    fact_sales = build_fact_sales(df, dim_product, dim_city, dim_date)

    logger.info(
        f"Star schema built: fact_sales={len(fact_sales)} rows, "
        f"dim_product={len(dim_product)}, dim_city={len(dim_city)}, "
        f"dim_date={len(dim_date)}"
    )
    return {
        "dim_product": dim_product,
        "dim_city": dim_city,
        "dim_date": dim_date,
        "fact_sales": fact_sales,
    }
