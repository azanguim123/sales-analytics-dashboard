-- Analysis queries on the `sales` table (PostgreSQL).
-- Note: `profit` is SIMULATED (the source dataset has no profit column), see README.

-- =====================================
-- BASIC KPIs
-- =====================================

-- Total sales, orders, customers and average order value
SELECT ROUND(SUM(sales), 2)                              AS total_sales,
       COUNT(DISTINCT order_id)                          AS total_orders,
       COUNT(DISTINCT customer_id)                       AS total_customers,
       ROUND(SUM(sales) / COUNT(DISTINCT order_id), 2)   AS avg_order_value
FROM sales;


-- =====================================
-- TIME ANALYSIS
-- =====================================

-- Sales per year and year-over-year growth
SELECT year,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(100.0 * (SUM(sales) - LAG(SUM(sales)) OVER (ORDER BY year))
             / LAG(SUM(sales)) OVER (ORDER BY year), 1) AS yoy_growth_pct
FROM sales
GROUP BY year
ORDER BY year;

-- Sales per month and month-over-month change
SELECT month_start,
       sales,
       sales - LAG(sales) OVER (ORDER BY month_start) AS change_vs_previous_month
FROM (
    SELECT DATE_TRUNC('month', order_date)::date AS month_start,
           ROUND(SUM(sales), 2)                  AS sales
    FROM sales
    GROUP BY 1
) monthly
ORDER BY month_start;

-- Seasonality: average share of yearly sales per calendar month
SELECT month,
       ROUND(100.0 * SUM(sales) / SUM(SUM(sales)) OVER (), 1) AS share_of_sales_pct
FROM sales
GROUP BY month
ORDER BY month;


-- =====================================
-- PRODUCT ANALYSIS
-- =====================================

-- Top 10 products by sales
SELECT product_name,
       ROUND(SUM(sales), 2) AS total_sales
FROM sales
GROUP BY product_name
ORDER BY total_sales DESC
LIMIT 10;

-- Sales by category and sub-category, with share of the category
SELECT category,
       sub_category,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(100.0 * SUM(sales) / SUM(SUM(sales)) OVER (PARTITION BY category), 1) AS share_of_category_pct
FROM sales
GROUP BY category, sub_category
ORDER BY category, sales DESC;


-- =====================================
-- CUSTOMER ANALYSIS
-- =====================================

-- Top 10 customers by sales
SELECT customer_id,
       customer_name,
       ROUND(SUM(sales), 2)       AS total_spent,
       COUNT(DISTINCT order_id)   AS orders
FROM sales
GROUP BY customer_id, customer_name
ORDER BY total_spent DESC
LIMIT 10;

-- Share of sales from the top 20 % of customers (Pareto check)
WITH per_customer AS (
    SELECT customer_id, SUM(sales) AS spent,
           NTILE(5) OVER (ORDER BY SUM(sales) DESC) AS quintile
    FROM sales
    GROUP BY customer_id
)
SELECT ROUND(100.0 * SUM(spent) FILTER (WHERE quintile = 1) / SUM(spent), 1) AS top20pct_customers_share
FROM per_customer;

-- Sales by segment
SELECT segment,
       COUNT(DISTINCT customer_id) AS customers,
       ROUND(SUM(sales), 2)        AS sales
FROM sales
GROUP BY segment
ORDER BY sales DESC;


-- =====================================
-- GEOGRAPHY & OPERATIONS
-- =====================================

-- Sales by region
SELECT region,
       ROUND(SUM(sales), 2) AS sales,
       COUNT(DISTINCT order_id) AS orders
FROM sales
GROUP BY region
ORDER BY sales DESC;

-- Average shipping time (days) per ship mode
SELECT ship_mode,
       ROUND(AVG(ship_date - order_date), 1) AS avg_days_to_ship,
       COUNT(DISTINCT order_id)              AS orders
FROM sales
GROUP BY ship_mode
ORDER BY avg_days_to_ship;


-- =====================================
-- ADVANCED: WINDOW FUNCTIONS
-- =====================================

-- Product ranking inside each category
SELECT *
FROM (
    SELECT category,
           product_name,
           ROUND(SUM(sales), 2) AS sales,
           RANK() OVER (PARTITION BY category ORDER BY SUM(sales) DESC) AS rank_in_category
    FROM sales
    GROUP BY category, product_name
) ranked
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;

-- Running total of sales by day
SELECT order_date,
       ROUND(SUM(SUM(sales)) OVER (ORDER BY order_date), 2) AS cumulative_sales
FROM sales
GROUP BY order_date
ORDER BY order_date;


-- =====================================
-- PROFIT (SIMULATED DATA - illustrative only)
-- =====================================

-- Simulated profit and margin by category
SELECT category,
       ROUND(SUM(profit), 2)                      AS simulated_profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 1) AS simulated_margin_pct
FROM sales
GROUP BY category
ORDER BY simulated_profit DESC;
