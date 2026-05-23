-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 38, Listing 38.7 - In DBSQL SQL Editor, click Schedule > add. Configure:
--
 

-- In DBSQL SQL Editor, click Schedule > add. Configure:
--   Cron    : 0 55 7 * * ? (07:55 Europe/London daily)
--   Warehouse: retail_bi
--   Run as  : sp-retail-alerts (service principal, Chapter 27)
--   Notify  : on failure to #retail-oncall
--
-- The SQL itself:
SELECT
    region_name,
    churn_rate,
    last_month_customers,
    CURRENT_TIMESTAMP() AS computed_at
FROM METRIC(main_prod.retail.churn_rate)
JOIN main_prod.retail.dim_region USING (region_id)
WHERE churn_rate > 0.035;

-- After the schedule fires, the result is available via the query's
-- last_execution endpoint and kept for 30 days.
