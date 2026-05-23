-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 43, Listing 43.11 - 1) The slow-request triage query: p95 latency by hour for the last day.
--
 

-- 1) The slow-request triage query: p95 latency by hour for the last day.
SELECT
    date_trunc('HOUR', request_time) AS hour,
    percentile_approx(execution_duration_ms, 0.95) AS p95_ms,
    percentile_approx(execution_duration_ms, 0.99) AS p99_ms,
    count(*) AS requests
FROM main_prod.retail_ops.recommender_inference_payload
WHERE request_time >= current_timestamp() - INTERVAL 1 DAY
GROUP BY 1
ORDER BY 1;

-- 2) The error-by-caller query: who is getting the most 4xx/5xx responses.
SELECT
    user                                 AS caller,
    count(*)                             AS total_requests,
    sum(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) AS errors,
    avg(CASE WHEN status_code >= 400 THEN 1.0 ELSE 0.0 END) * 100 AS error_pct
FROM main_prod.retail_ops.recommender_inference_payload
WHERE request_time >= current_timestamp() - INTERVAL 1 DAY
GROUP BY user
HAVING error_pct > 1
ORDER BY error_pct DESC;

-- 3) The cost-by-caller query for an LLM endpoint.
SELECT
    user,
    sum(input_token_count)  AS input_tokens,
    sum(output_token_count) AS output_tokens,
    sum(input_token_count)  * 0.0000002 +
    sum(output_token_count) * 0.0000006 AS estimated_usd
FROM main_prod.retail_ops.llm_inference_payload
WHERE request_time >= current_timestamp() - INTERVAL 1 DAY
GROUP BY user
ORDER BY estimated_usd DESC
LIMIT 20;
