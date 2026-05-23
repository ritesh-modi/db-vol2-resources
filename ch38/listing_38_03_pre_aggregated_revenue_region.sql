-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 38, Listing 38.3 - Pre-aggregated revenue by region, refreshed every hour.
--
 

-- Pre-aggregated revenue by region, refreshed every hour.
CREATE MATERIALIZED VIEW main_prod.retail.mv_revenue_by_region
    SCHEDULE CRON '0 0 * * * ?' AT TIME ZONE 'Europe/London'   -- hourly on the hour
    COMMENT 'Sum of revenue by region by month, last 12 months.'
    TBLPROPERTIES (
        'pipelines.trigger.interval' = '1 hour',
        'delta.enableChangeDataFeed' = 'false'
    )
AS
SELECT
    r.region_name,
    DATE_TRUNC('month', o.order_date) AS month,
    SUM(o.total_amount) AS revenue,
    COUNT(DISTINCT o.order_id) AS orders
FROM main_prod.retail.gold_orders o
JOIN main_prod.retail.dim_region  r ON o.region_id = r.region_id
WHERE o.order_status = 'completed'
  AND o.order_date >= CURRENT_DATE() - INTERVAL 12 MONTHS
GROUP BY r.region_name, month;

-- Query the MV from the dashboard SQL. 50ms every time, no matter what
-- the base table did between refreshes.
SELECT * FROM main_prod.retail.mv_revenue_by_region
WHERE month >= '2026-01-01'
ORDER BY month DESC, revenue DESC;

-- Manually trigger a refresh (useful during development).
REFRESH MATERIALIZED VIEW main_prod.retail.mv_revenue_by_region;

-- Check refresh status and history.
DESCRIBE EXTENDED main_prod.retail.mv_revenue_by_region;
SELECT *
FROM system.lakeflow.pipeline_run_timeline
WHERE pipeline_id = (SELECT pipeline_id FROM information_schema.views
                     WHERE table_name = 'mv_revenue_by_region')
ORDER BY start_time DESC
LIMIT 10;
