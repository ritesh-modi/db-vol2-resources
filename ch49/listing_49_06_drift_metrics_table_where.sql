-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 49, Listing 49.6 - The drift metrics table is where alerts are born. Each row is one
--
 

-- The drift metrics table is where alerts are born. Each row is one
-- (column, window, metric) triple with a computed value and an optional
-- is_threshold_violated flag.

DESCRIBE main_prod.retail_ops.user_features_drift_metrics;

-- Columns:
--   window                  STRUCT<start, end>
--   granularity             STRING
--   slice_key / slice_value
--   column_name             STRING
--   drift_type              STRING  ('CONSECUTIVE' | 'BASELINE')
--   js_divergence           DOUBLE
--   ks_statistic            DOUBLE
--   chi_squared_test        STRUCT<statistic: DOUBLE, p_value: DOUBLE>
--   l_infinity_distance     DOUBLE
--   population_stability_index DOUBLE
--   num_null_rate_delta     DOUBLE

-- What drifted beyond threshold in the last week?
SELECT
    window.start           AS window_start,
    column_name,
    drift_type,            -- baseline vs consecutive
    ROUND(population_stability_index, 3) AS psi,
    ROUND(js_divergence, 3)              AS js,
    ROUND(chi_squared_test.p_value, 3)   AS chi_pvalue
FROM main_prod.retail_ops.user_features_drift_metrics
WHERE window.end >= current_timestamp() - INTERVAL 7 DAYS
  AND granularity = '1 day'
  AND (population_stability_index > 0.25
       OR js_divergence > 0.1
       OR chi_squared_test.p_value < 0.01)
ORDER BY psi DESC;
