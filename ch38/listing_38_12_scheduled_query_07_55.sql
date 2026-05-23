-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 38, Listing 38.12 - Scheduled query at 07:55 daily. Result feeds an alert.
--
 

-- Scheduled query at 07:55 daily. Result feeds an alert.
-- Created in the DBSQL UI; SQL and settings captured here for version control.

SELECT r.region_name, m.churn_rate
FROM METRIC(main_prod.retail.churn_rate) m
JOIN main_prod.retail.dim_region r USING (region_id)
WHERE m.churn_rate > 0.035;

-- Alert condition: any rows returned => PAGE.
-- Notifications: #retail-oncall (Slack), retail-retention@corp.com (email).
-- Mute: only by on-call manager via SDK during declared incidents.
