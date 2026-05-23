-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 49, Listing 49.13 - Panel 1: drift heatmap. One row per (feature, day) with a status.
--
 

-- Panel 1: drift heatmap. One row per (feature, day) with a status.
SELECT
    window.start            AS day,
    column_name             AS feature,
    ROUND(population_stability_index, 3) AS psi,
    CASE
        WHEN population_stability_index < 0.10 THEN 'green'
        WHEN population_stability_index < 0.25 THEN 'yellow'
        ELSE 'red'
    END                     AS status
FROM main_prod.retail_ops.user_features_drift_metrics
WHERE granularity = '1 day'
  AND window.end >= current_timestamp() - INTERVAL 30 DAYS
  AND slice_value IS NULL
  AND column_name IN ('spend_30d', 'orders_30d',
                      'days_since_last_order', 'top_category_90d');

-- Panel 2: AUC trend with 7-day moving average.
WITH daily AS (
    SELECT
        window.start AS day,
        performance.roc_auc AS auc
    FROM main_prod.retail_ops.recommender_inference_profile_metrics
    WHERE log_type = 'PERFORMANCE'
      AND granularity = '1 day'
      AND slice_value IS NULL
      AND window.end >= current_timestamp() - INTERVAL 60 DAYS
)
SELECT
    day,
    auc,
    avg(auc) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)
                               AS auc_7d_avg,
    0.80 AS slo_floor
FROM daily
ORDER BY day;

-- Panel 3: label-arrival counts per day.
SELECT
    window.start AS day,
    SUM(count_complete) AS labeled_rows,
    SUM(count)          AS total_rows,
    ROUND(SUM(count_complete) * 100.0 / SUM(count), 1) AS label_coverage_pct
FROM main_prod.retail_ops.recommender_inference_profile_metrics
WHERE log_type = 'PERFORMANCE'
  AND granularity = '1 day'
  AND window.end >= current_timestamp() - INTERVAL 30 DAYS
GROUP BY day
ORDER BY day;
