-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 46, Listing 46.13 - Trace rows land in a managed UC Delta table. The schema is fixed:
--
 

-- Trace rows land in a managed UC Delta table. The schema is fixed:
--   trace_id, span_id, parent_span_id, name, span_type,
--   start_time, end_time, inputs (STRUCT), outputs (STRUCT),
--   status (OK / ERROR), attributes (MAP)

-- The slowest retrieval sub-spans in the last hour.
SELECT
    trace_id,
    name,
    span_type,
    (end_time - start_time) / 1e6 AS duration_ms,
    inputs.query
FROM mlflow_traces.retail_rag_traces
WHERE span_type = 'RETRIEVER'
  AND start_time >= current_timestamp() - INTERVAL 1 HOUR
ORDER BY duration_ms DESC
LIMIT 20;

-- Error rate per sub-span over the last day.
SELECT
    name,
    count(*) AS calls,
    sum(CASE WHEN status = 'ERROR' THEN 1 ELSE 0 END) AS errors,
    avg(CASE WHEN status = 'ERROR' THEN 1.0 ELSE 0.0 END) * 100 AS err_pct
FROM mlflow_traces.retail_rag_traces
WHERE start_time >= current_timestamp() - INTERVAL 1 DAY
GROUP BY name
ORDER BY err_pct DESC;

-- Traces where retrieval was weak (top score below threshold).
SELECT
    trace_id,
    inputs.query,
    attributes['top_score'] AS top_score
FROM mlflow_traces.retail_rag_traces
WHERE name = 'rerank'
  AND cast(attributes['top_score'] AS DOUBLE) < 0.5
  AND start_time >= current_timestamp() - INTERVAL 1 DAY
LIMIT 100;
