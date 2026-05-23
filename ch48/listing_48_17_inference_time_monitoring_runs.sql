-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 48, Listing 48.17 - Inference-time monitoring. Runs every hour on the inference table.
--
 

-- Inference-time monitoring. Runs every hour on the inference table.
-- Writes a row to a metrics table; a dashboard visualizes; alerts fire
-- on threshold crossings.

INSERT INTO main_prod.retail_ops.inference_metrics
SELECT
    date_trunc('HOUR', request_time)                    AS hour,
    'retail-recommender'                                AS endpoint,
    count(*)                                            AS total_requests,
    avg(CASE WHEN status_code >= 500 THEN 1 ELSE 0 END) AS error_rate,
    avg(CASE WHEN status_code = 429 THEN 1 ELSE 0 END)  AS throttle_rate,
    percentile_approx(execution_duration_ms, 0.50)      AS p50_ms,
    percentile_approx(execution_duration_ms, 0.95)      AS p95_ms,
    percentile_approx(execution_duration_ms, 0.99)      AS p99_ms,
    avg(CASE WHEN request.user_id IS NULL THEN 1 ELSE 0 END) AS null_user_id_rate,
    avg(size(response.predictions))                      AS avg_pred_count,
    avg(CASE WHEN response.refusal_reason IS NOT NULL THEN 1 ELSE 0 END)
        AS refusal_rate
FROM main_prod.retail_ops.recommender_inference_payload
WHERE request_time BETWEEN current_timestamp() - INTERVAL 1 HOUR
                       AND current_timestamp()
GROUP BY 1, 2;
