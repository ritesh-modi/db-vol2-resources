-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 38, Listing 38.10 - 2a. Revenue by region by month, 12-month window. Hourly refresh.
--
 

-- 2a. Revenue by region by month, 12-month window. Hourly refresh.
CREATE MATERIALIZED VIEW main_prod.retail.mv_revenue_by_region_month
    SCHEDULE CRON '0 0 * * * ?' AT TIME ZONE 'Europe/London'
AS
SELECT r.region_name, DATE_TRUNC('month', o.order_date) AS month,
       SUM(o.total_amount) AS revenue, COUNT(DISTINCT o.order_id) AS orders
FROM main_prod.retail.gold_orders o
JOIN main_prod.retail.dim_region  r ON o.region_id = r.region_id
WHERE o.order_status = 'completed'
  AND o.order_date >= CURRENT_DATE() - INTERVAL 12 MONTHS
GROUP BY r.region_name, month;

-- 2b. Top products by revenue, current quarter. Hourly refresh.
CREATE MATERIALIZED VIEW main_prod.retail.mv_top_products_this_quarter
    SCHEDULE CRON '15 0 * * * ?' AT TIME ZONE 'Europe/London'
AS
SELECT p.category, p.product_name,
       SUM(o.total_amount) AS revenue, COUNT(*) AS orders
FROM main_prod.retail.gold_orders o
JOIN main_prod.retail.dim_product p ON o.product_id = p.product_id
WHERE o.order_date >= DATE_TRUNC('quarter', CURRENT_DATE())
  AND o.order_status = 'completed'
GROUP BY p.category, p.product_name;

-- 2c. Churn rate by region, last full month. Daily refresh at 05:00.
CREATE MATERIALIZED VIEW main_prod.retail.mv_churn_by_region
    SCHEDULE CRON '0 0 5 * * ?' AT TIME ZONE 'Europe/London'
AS
SELECT region_id, month, churn_rate
FROM METRIC(main_prod.retail.churn_rate);

-- 2d. Active customers trend, 12-month window. Daily refresh.
CREATE MATERIALIZED VIEW main_prod.retail.mv_active_customers_trend
    SCHEDULE CRON '30 0 5 * * ?' AT TIME ZONE 'Europe/London'
AS
SELECT month, region_id, active_customers
FROM METRIC(main_prod.retail.active_customers)
WHERE month >= CURRENT_DATE() - INTERVAL 12 MONTHS;
