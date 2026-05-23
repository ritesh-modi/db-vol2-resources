-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 49, Listing 49.10 - The alert query. Runs on whatever schedule the alert is set to
--
 

-- The alert query. Runs on whatever schedule the alert is set to
-- (hourly or every 10 minutes is typical). Returns row count of
-- violations; the alert condition fires when count > 0.

SELECT count(*) AS violations
FROM main_prod.retail_ops.user_features_drift_metrics
WHERE window.end >= current_timestamp() - INTERVAL 1 DAY
  AND (
      population_stability_index > 0.25
   OR js_divergence              > 0.15
   OR chi_squared_test.p_value   < 0.01
  )
  AND column_name IN (
      'spend_30d',
      'orders_30d',
      'days_since_last_order',
      'top_category_90d'
  );
