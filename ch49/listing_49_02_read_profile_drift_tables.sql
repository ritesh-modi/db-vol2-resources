-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 49, Listing 49.2 - Read the profile and drift tables like any other UC tables.
--
 

-- Read the profile and drift tables like any other UC tables.
-- Names come from the monitor.describe() output after creation.

-- What does spend_30d look like today, sliced by category?
SELECT
    window.start                AS day,
    slice_value                 AS category,
    count,
    num_nulls,
    num_distinct,
    min, max,
    quantiles.q50               AS median,
    frequent_values[0]          AS mode
FROM main_prod.retail_ops.user_features_profile_metrics
WHERE column_name = 'spend_30d'
  AND window.end  >= current_timestamp() - INTERVAL 14 DAYS
ORDER BY day, slice_value;

-- Which columns drifted the most last week?
SELECT
    column_name,
    metric_name,
    metric_value,
    threshold_value,
    is_threshold_violated
FROM main_prod.retail_ops.user_features_drift_metrics
WHERE window.end >= current_timestamp() - INTERVAL 7 DAYS
  AND is_threshold_violated = true
ORDER BY metric_value DESC;
