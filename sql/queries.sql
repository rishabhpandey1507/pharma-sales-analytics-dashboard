-- PharmaLens analytical queries (SQLite, table: sales)

-- 1. Revenue and units by therapy area
SELECT therapy_area,
       COUNT(*)        AS orders,
       SUM(units_sold) AS units,
       SUM(revenue)    AS revenue,
       ROUND(SUM(revenue) * 100.0 / (SELECT SUM(revenue) FROM sales), 1) AS revenue_share_pct
FROM sales
GROUP BY therapy_area
ORDER BY revenue DESC;

-- 2. Revenue by region
SELECT region, COUNT(*) AS orders, SUM(units_sold) AS units, SUM(revenue) AS revenue
FROM sales
GROUP BY region
ORDER BY revenue DESC;

-- 3. Monthly revenue trend with month-on-month growth
WITH monthly AS (
    SELECT strftime('%Y-%m', date) AS month, SUM(revenue) AS revenue
    FROM sales GROUP BY month
)
SELECT month, revenue,
       ROUND((revenue - LAG(revenue) OVER (ORDER BY month)) * 100.0
             / LAG(revenue) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM monthly
ORDER BY month;

-- 4. Top product in each therapy area
SELECT therapy_area, product, SUM(revenue) AS revenue
FROM sales
GROUP BY therapy_area, product
HAVING revenue = (
    SELECT MAX(p.revenue) FROM (
        SELECT therapy_area, SUM(revenue) AS revenue
        FROM sales GROUP BY therapy_area, product
    ) p WHERE p.therapy_area = sales.therapy_area
)
ORDER BY revenue DESC;

-- 5. Channel mix
SELECT channel, COUNT(*) AS orders, SUM(revenue) AS revenue,
       ROUND(AVG(revenue), 0) AS avg_order_value,
       ROUND(AVG(discount_pct), 1) AS avg_discount_pct
FROM sales
GROUP BY channel
ORDER BY revenue DESC;

-- 6. Revenue per unit by therapy area (price vs volume)
SELECT therapy_area,
       SUM(units_sold) AS units,
       SUM(revenue) AS revenue,
       ROUND(SUM(revenue) / SUM(units_sold), 0) AS revenue_per_unit
FROM sales
GROUP BY therapy_area
ORDER BY revenue_per_unit DESC;
