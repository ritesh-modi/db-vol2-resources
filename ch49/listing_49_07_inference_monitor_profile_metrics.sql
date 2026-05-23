-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 49, Listing 49.7 - For an Inference monitor, the profile_metrics table also records
--
 

-- For an Inference monitor, the profile_metrics table also records
-- the computed accuracy metrics as rows with log_type='PERFORMANCE'.
-- That is how we chart model quality over time.

SELECT
    window.start           AS day,
    slice_value            AS user_segment,
    ROUND(performance.roc_auc, 4)            AS auc,
    ROUND(performance.precision_at_k.k_5, 4) AS prec_at_5,
    ROUND(performance.log_loss, 4)           AS log_loss,
    count_complete                            AS labeled_rows_available
FROM main_prod.retail_ops.recommender_inference_profile_metrics
WHERE log_type = 'PERFORMANCE'
  AND window.end >= current_timestamp() - INTERVAL 30 DAYS
  AND granularity = '1 day'
ORDER BY day DESC, user_segment;
