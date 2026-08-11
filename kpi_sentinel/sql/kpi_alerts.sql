
-- KPI Sentinel — KPI Queries & Threshold-Based Alerts
--1. Monthly revenue trend
SELECT
    d.year,
    d.month,
    d.month_name,
    SUM(f.revenue) AS total_revenue,
    COUNT(DISTINCT f.order_id) AS total_orders
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

--2. Revenue by city
SELECT
    c.city,
    c.state,
    SUM(f.revenue) AS total_revenue,
    COUNT(DISTINCT f.order_id) AS total_orders
FROM fact_sales f
JOIN dim_city c ON f.city_id = c.city_id
GROUP BY c.city, c.state
ORDER BY total_revenue DESC;

--3. Top products by revenue
SELECT
    p.product_name,
    p.category,
    SUM(f.quantity_ordered) AS units_sold,
    SUM(f.revenue) AS total_revenue
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.product_name, p.category
ORDER BY total_revenue DESC;

--4. ALERT: Month-over-month revenue drop > 15% by city
-- This is the "Sentinel" logic: flags any city whose revenue dropped
-- more than 15% compared to the previous month.
WITH monthly_city_revenue AS (
    SELECT
        c.city,
        d.year,
        d.month,
        SUM(f.revenue) AS revenue
    FROM fact_sales f
    JOIN dim_city c ON f.city_id = c.city_id
    JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY c.city, d.year, d.month
),
with_prev AS (
    SELECT
        city,
        year,
        month,
        revenue,
        LAG(revenue) OVER (PARTITION BY city ORDER BY year, month) AS prev_revenue
    FROM monthly_city_revenue
)
SELECT
    city,
    year,
    month,
    revenue,
    prev_revenue,
    ROUND(((revenue - prev_revenue) / prev_revenue) * 100, 1) AS pct_change
FROM with_prev
WHERE prev_revenue IS NOT NULL
  AND (revenue - prev_revenue) / prev_revenue < -0.15   -- threshold: -15%
ORDER BY pct_change ASC;

--5. ALERT: Product below minimum monthly units sold (understock/underperformance signal)
WITH monthly_product_units AS (
    SELECT
        p.product_name,
        d.year,
        d.month,
        SUM(f.quantity_ordered) AS units_sold
    FROM fact_sales f
    JOIN dim_product p ON f.product_id = p.product_id
    JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY p.product_name, d.year, d.month
)
SELECT *
FROM monthly_product_units
WHERE units_sold < 50   -- threshold: adjust based on product mix
ORDER BY units_sold ASC;
