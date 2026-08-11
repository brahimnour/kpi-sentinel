
-- KPI Sentinel — Sales Data Warehouse Schema (Star Schema)
-- Database: PostgreSQL
DROP TABLE IF EXISTS fact_sales CASCADE;
DROP TABLE IF EXISTS dim_product CASCADE;
DROP TABLE IF EXISTS dim_city CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;

--DIMENSIONS

CREATE TABLE dim_product (
    product_id      SERIAL PRIMARY KEY,
    product_name    VARCHAR(100) NOT NULL UNIQUE,
    category        VARCHAR(50)  NOT NULL
);

CREATE TABLE dim_city (
    city_id         SERIAL PRIMARY KEY,
    city            VARCHAR(50) NOT NULL,
    state           VARCHAR(10) NOT NULL,
    UNIQUE (city, state)
);

CREATE TABLE dim_date (
    date_id         INT PRIMARY KEY,        -- format YYYYMMDD
    full_date       DATE NOT NULL UNIQUE,
    year            INT NOT NULL,
    quarter         VARCHAR(2) NOT NULL,
    month           INT NOT NULL,
    month_name      VARCHAR(15) NOT NULL,
    day             INT NOT NULL,
    weekday_name    VARCHAR(15) NOT NULL,
    is_weekend      BOOLEAN NOT NULL
);

--FACT TABLE

CREATE TABLE fact_sales (
    sale_id             SERIAL PRIMARY KEY,
    order_id            INT NOT NULL,
    product_id          INT NOT NULL REFERENCES dim_product(product_id),
    city_id             INT NOT NULL REFERENCES dim_city(city_id),
    date_id             INT NOT NULL REFERENCES dim_date(date_id),
    quantity_ordered    INT NOT NULL,
    price_each          NUMERIC(10,2) NOT NULL,
    revenue             NUMERIC(12,2) NOT NULL,
    order_hour          INT NOT NULL CHECK (order_hour BETWEEN 0 AND 23)
);

-- Indexes for fast KPI aggregation queries
CREATE INDEX idx_fact_sales_product ON fact_sales(product_id);
CREATE INDEX idx_fact_sales_city    ON fact_sales(city_id);
CREATE INDEX idx_fact_sales_date    ON fact_sales(date_id);
